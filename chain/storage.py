import sqlite3
import json
import os
from .block import Block
from .transaction import Transaction
from sol.bytecode import Principal

class Storage:
    def __init__(self, db_path="blockchain.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Initialize the database tables."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Blocks table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS blocks (
                idx INTEGER PRIMARY KEY,
                timestamp REAL,
                transactions TEXT,
                previous_hash TEXT,
                hash TEXT,
                nonce INTEGER,
                validator TEXT,
                signature TEXT
            )
        ''')
        
        # Account State table (address -> balance, code, storage, owner_app)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS accounts (
                address TEXT PRIMARY KEY,
                balance INTEGER DEFAULT 0,
                code TEXT,
                storage TEXT,
                owner_app TEXT
            )
        ''')
        
        # App Registry table (app_id -> public_key)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS apps (
                app_id TEXT PRIMARY KEY,
                public_key TEXT
            )
        ''')

        # Transactions table (hash -> data, block_idx, status, events, error, contract_address)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                hash TEXT PRIMARY KEY,
                data TEXT,
                block_idx INTEGER,
                status TEXT,
                events TEXT,
                error TEXT,
                timestamp REAL,
                contract_address TEXT
            )
        ''')
        
        # Schema migration: add contract_address column if it doesn't exist
        try:
            cursor.execute('ALTER TABLE transactions ADD COLUMN contract_address TEXT')
        except sqlite3.OperationalError:
            pass  # Column already exists
        
        conn.commit()
        conn.close()

    def save_block(self, block):
        """Save a block to the database."""
        conn = sqlite3.connect(self.db_path)
        try:
            cursor = conn.cursor()
            
            # Serialize transactions
            tx_list = []
            for tx in block.transactions:
                # Convert Transaction object to dict if needed
                if hasattr(tx, 'to_dict'):
                    tx_data = tx.to_dict()
                else:
                    # Manual serialization if to_dict not available
                    tx_data = {
                        "principal_type": tx.principal_type,
                        "principal_id": tx.principal_id,
                        "app_id": tx.app_id,
                        "type": tx.type,
                        "payload": tx.payload,
                        "auth": tx.auth,
                        "timestamp": tx.timestamp,
                        "gas_limit": tx.gas_limit
                    }
                tx_list.append(tx_data)
                
            transactions_json = json.dumps(tx_list)
            
            cursor.execute('''
                INSERT OR REPLACE INTO blocks (idx, timestamp, transactions, previous_hash, hash, nonce, validator, signature)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (block.index, block.timestamp, transactions_json, block.previous_hash, block.hash, 0, block.validator, block.signature))
            
            # Save individual transactions
            # We need to pass in receipts if available, but save_block is called from Blockchain which has receipts.
            # However, save_block signature is just (block).
            # We can update transactions later or assume they are successful if in a block?
            # Actually, failed txs are also in a block.
            # We need the status/events.
            # For now, let's just index them so we can find them. Status might be missing if we don't pass it.
            # Ideally, Blockchain.add_block calls save_block AND save_receipts.
            # Or we update save_block to take receipts.
            # Let's add a save_transaction method and call it from Blockchain.
            
            conn.commit()
        finally:
            conn.close()

    def get_block(self, index_or_hash):
        """Retrieve a block by index or hash."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if isinstance(index_or_hash, int):
            cursor.execute('SELECT * FROM blocks WHERE idx = ?', (index_or_hash,))
        else:
            cursor.execute('SELECT * FROM blocks WHERE hash = ?', (index_or_hash,))
            
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
            
        idx, timestamp, transactions_json, previous_hash, block_hash, nonce, validator, signature = row
        
        # Deserialize transactions
        tx_data_list = json.loads(transactions_json)
        transactions = []
        for tx_data in tx_data_list:
            transactions.append(Transaction(
                tx_data['principal_type'],
                tx_data['principal_id'],
                tx_data.get('app_id'),
                tx_data['type'],
                tx_data['payload'],
                tx_data.get('auth', {}),
                timestamp=tx_data.get('timestamp'),
                gas_limit=tx_data.get('gas_limit')
            ))
            
        block = Block(idx, transactions, previous_hash, validator, signature)
        block.timestamp = timestamp
        block.hash = block_hash
        return block

    def get_latest_block(self):
        """Retrieve the latest block."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM blocks ORDER BY idx DESC LIMIT 1')
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
            
        return self.get_block(row[0]) # row[0] is idx

    def get_account(self, address):
        """Retrieve account state."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT balance, code, storage, owner_app FROM accounts WHERE address = ?', (address,))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
            
        balance, code, storage_json, owner_app = row
        return {
            "balance": balance,
            "code": code,
            "storage": json.loads(storage_json) if storage_json else {},
            "owner_app": owner_app
        }

    def save_account(self, address, state):
        """Save account state."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        storage_json = json.dumps(state.get("storage", {}))
        
        cursor.execute('''
            INSERT OR REPLACE INTO accounts (address, balance, code, storage, owner_app)
            VALUES (?, ?, ?, ?, ?)
        ''', (address, state.get("balance", 0), state.get("code"), storage_json, state.get("owner_app")))
        
        conn.commit()
        conn.close()

    def get_app(self, app_id):
        """Retrieve app public key."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT public_key FROM apps WHERE app_id = ?', (app_id,))
        row = cursor.fetchone()
        conn.close()
        return row[0] if row else None

    def save_app(self, app_id, public_key):
        """Register an app."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('INSERT OR REPLACE INTO apps (app_id, public_key) VALUES (?, ?)', (app_id, public_key))
        conn.commit()
        conn.close()

    def _json_serializer(self, obj):
        """Helper to serialize objects like Principal"""
        if isinstance(obj, Principal):
            return obj.id
        raise TypeError(f"Object of type {obj.__class__.__name__} is not JSON serializable")

    def save_transaction(self, tx_hash, tx_data, block_idx, status, events, error, timestamp, contract_address=None):
        """Save transaction details."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO transactions (hash, data, block_idx, status, events, error, timestamp, contract_address)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            tx_hash, 
            json.dumps(tx_data, default=self._json_serializer), 
            block_idx, 
            status, 
            json.dumps(events, default=self._json_serializer), 
            error, 
            timestamp, 
            contract_address
        ))
        conn.commit()
        conn.close()

    def get_transaction(self, tx_hash):
        """Retrieve transaction details."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM transactions WHERE hash = ?', (tx_hash,))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
            
        # hash, data, block_idx, status, events, error, timestamp, contract_address
        return {
            "hash": row[0],
            "data": json.loads(row[1]),
            "block_idx": row[2],
            "status": row[3],
            "events": json.loads(row[4]),
            "error": row[5],
            "timestamp": row[6],
            "contract_address": row[7] if len(row) > 7 else None
        }

    def reindex_transactions(self):
        """Backfill transactions table from blocks."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if we need to reindex (simple check: if empty)
        cursor.execute('SELECT count(*) FROM transactions')
        if cursor.fetchone()[0] > 0:
            conn.close()
            return

        print("Reindexing transactions...")
        cursor.execute('SELECT idx, transactions, timestamp FROM blocks')
        rows = cursor.fetchall()
        
        count = 0
        for idx, txs_json, ts in rows:
            txs = json.loads(txs_json)
            for tx in txs:
                # Calculate hash if missing (it should be there now, but for old blocks might be missing in JSON)
                # We need to reconstruct Transaction object to calc hash if needed, 
                # but let's assume we can just use what we have or calc it from dict.
                # Transaction.to_dict() now includes hash, but old blocks saved before that won't have it in JSON.
                
                tx_hash = tx.get("hash")
                if not tx_hash:
                    # Re-calculate hash
                    # We need to match the fields used in Transaction.calculate_hash
                    # principal_type, principal_id, app_id, type, payload, timestamp
                    # We can use the helper from Transaction class if we import it, or just replicate logic.
                    # Importing Transaction is available.
                    try:
                        t_obj = Transaction(
                            tx['principal_type'],
                            tx['principal_id'],
                            tx.get('app_id'),
                            tx['type'],
                            tx['payload'],
                            tx.get('auth'),
                            tx.get('timestamp', ts) # Use block ts if tx ts missing
                        )
                        tx_hash = t_obj.calculate_hash()
                        tx['hash'] = tx_hash # Update dict for storage
                    except:
                        continue

                # Insert with default status
                cursor.execute('''
                    INSERT OR IGNORE INTO transactions (hash, data, block_idx, status, events, error, timestamp)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    tx_hash, 
                    json.dumps(tx), 
                    idx, 
                    "MINED", 
                    "[]", 
                    "", 
                    tx.get('timestamp', ts)
                ))
                count += 1
        
        conn.commit()
        conn.close()
        print(f"Reindexed {count} transactions.")

    def get_all_accounts(self):
        """Retrieve all accounts."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT address, balance, code, storage, owner_app FROM accounts')
        rows = cursor.fetchall()
        conn.close()
        
        accounts = {}
        for row in rows:
             address, balance, code, storage_json, owner_app = row
             accounts[address] = {
                "balance": balance,
                "code": code,
                "storage": json.loads(storage_json) if storage_json else {},
                "owner_app": owner_app
             }
        return accounts

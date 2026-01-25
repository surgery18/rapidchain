from .block import Block
from .transaction import Transaction
from sol.bytecode import Principal

from .storage import Storage

class Blockchain:
    def __init__(self, db_path="blockchain.db"):
        self.storage = Storage(db_path)
        self.pending_transactions = []
        self.difficulty = 2
        self.mining_reward = 100
        self.receipts = {} # Map tx_hash -> {status, events, error}
        
        # Ensure transactions are indexed
        self.storage.reindex_transactions()
        
        # Initialize Genesis Block if chain is empty
        if not self.storage.get_latest_block():
            genesis = self.create_genesis_block()
            self.storage.save_block(genesis)
            # Initialize System account
            self.storage.save_account("System", {"balance": 1_000_000_000, "code": None, "storage": {}, "owner_app": None})
            
    @property
    def chain(self):
        # For backward compatibility / debugging, though inefficient for large chains
        # We might want to remove this property eventually
        latest = self.storage.get_latest_block()
        if not latest: return []
        # Reconstruct chain (expensive!) - mostly for tests that inspect self.chain
        # For now, let's just return a list with the latest block to avoid full scan
        return [latest] 

    @property
    def state(self):
        # This is tricky as state is now in DB. 
        # We return a proxy or just raise error if accessed directly?
        # For now, let's return a dict-like object that queries DB?
        # Or better, let's refactor the code to not access .state directly.
        # But for minimal friction, let's implement a simple cache or just rely on methods.
        # Actually, let's just use a helper to access state.
        return self._StateProxy(self.storage)

    class _StateProxy:
        def __init__(self, storage):
            self.storage = storage
        
        def __getitem__(self, key):
            acc = self.storage.get_account(key)
            if not acc:
                raise KeyError(key)
            return acc
            
        def __setitem__(self, key, value):
            self.storage.save_account(key, value)
            
        def __contains__(self, key):
            return self.storage.get_account(key) is not None
            
        def get(self, key, default=None):
            acc = self.storage.get_account(key)
            return acc if acc else default

        def items(self):
            return self.storage.get_all_accounts().items()

    @property
    def app_registry(self):
        return self._AppRegistryProxy(self.storage)

    class _AppRegistryProxy:
        def __init__(self, storage):
            self.storage = storage
            
        def get(self, key):
            return self.storage.get_app(key)
            
        def __setitem__(self, key, value):
            self.storage.save_app(key, value)

    def create_genesis_block(self):
        genesis = Block(0, [], "0")
        genesis.timestamp = 0.0 # Fixed timestamp for consistency
        genesis.hash = genesis.calculate_hash()
        return genesis

    def get_latest_block(self):
        return self.storage.get_latest_block()

    def add_transaction(self, transaction):
        # Verify transaction signature/format before adding to pool
        if not self.verify_transaction(transaction):
            print("Invalid transaction rejected")
            return False
            
        self.pending_transactions.append(transaction)
        return True

    def add_block(self, new_block):
        latest = self.get_latest_block()
        if latest:
            new_block.previous_hash = latest.hash
            new_block.index = latest.index + 1
        else:
             new_block.previous_hash = "0"
             new_block.index = 0
             
        new_block.hash = new_block.calculate_hash()
        
        if not self.verify_block(new_block):
            print("Block verification failed")
            return
            
        self.storage.save_block(new_block)
        self.execute_block(new_block)

    def register_app(self, app_id, public_key_hex):
        self.storage.save_app(app_id, public_key_hex)
        print(f"Registered App: {app_id}")

    def execute_block(self, block):
        print(f"Executing block #{block.index}...")
        for tx in block.transactions:
            # Handle both object and dict representation
            if isinstance(tx, dict):
                principal_type = tx['principal_type']
                principal_id = tx['principal_id']
                app_id = tx.get('app_id')
                tx_type = tx['type']
                payload = tx['payload']
                auth = tx.get('auth', {})
                tx_obj = Transaction(principal_type, principal_id, app_id, tx_type, payload, auth)
            else:
                principal_type = tx.principal_type
                principal_id = tx.principal_id
                app_id = tx.app_id
                tx_type = tx.type
                payload = tx.payload
                auth = tx.auth
                gas_limit = getattr(tx, 'gas_limit', None)
                tx_obj = tx

            # Verify Transaction
            if not self.verify_transaction(tx_obj):
                print(f"Skipping invalid transaction: {tx_obj}")
                continue
            
            tx_hash = tx_obj.calculate_hash()

            # Construct Msg Context
            # Use Principal object instead of dict for VM compatibility
            sender_id = self.get_principal_hash(principal_type, principal_id, app_id)
            msg_sender = Principal(principal_type, sender_id)
            msg_app = self.get_principal_hash("APP", app_id, None) if app_id else None
            
            # Determine effective sender address for transfers/calls
            # For WALLET, it's the principal_id (address).
            # For USER/APP, it's the principal hash.
            sender_address = msg_sender.id

            try:
                if tx_type == "TRANSFER":
                    receiver = payload.get("receiver") # Receiver is now in payload
                    self._execute_transfer(sender_address, receiver, payload)
                    self.receipts[tx_hash] = {"status": "SUCCESS", "events": []}
                elif tx_type == "DEPLOY":
                    # Pass timestamp for deterministic address generation
                    contract_addr = self._execute_deploy(sender_address, payload, msg_app, tx_obj.timestamp, getattr(tx_obj, 'gas_limit', None))
                    self.receipts[tx_hash] = {"status": "SUCCESS", "events": [], "contract_address": contract_addr}
                elif tx_type == "CALL":
                    events = self._execute_call(sender_address, payload, msg_sender, msg_app, getattr(tx_obj, 'gas_limit', None))
                    self.receipts[tx_hash] = {"status": "SUCCESS", "events": events}
                elif tx_type == "DATA":
                    self._execute_data(sender_address, payload)
                    self.receipts[tx_hash] = {"status": "SUCCESS", "events": []}
                elif tx_type == "ADMIN_FUND":
                    self._execute_admin_fund(sender_address, payload)
                    self.receipts[tx_hash] = {"status": "SUCCESS", "events": []}
            except Exception as e:
                print(f"Transaction execution failed: {e}")
                self.receipts[tx_hash] = {"status": "FAILED", "error": str(e), "events": []}
            
            # Save transaction receipt to DB
            receipt = self.receipts[tx_hash]
            self.storage.save_transaction(
                tx_hash, 
                tx_obj.to_dict(), 
                block.index, 
                receipt["status"], 
                receipt["events"], 
                receipt.get("error", ""),
                tx_obj.timestamp,
                receipt.get("contract_address")  # Pass contract address for DEPLOY txs
            )

    def get_principal_hash(self, p_type, p_id, app_id):
        import hashlib
        if p_type == "WALLET":
            return p_id # Wallet address is already a hash/id
        elif p_type == "APP":
            return "0x" + hashlib.sha256(f"APP:{p_id}".encode()).hexdigest()[:40]
        elif p_type == "USER":
            return "0x" + hashlib.sha256(f"{app_id}|{p_id}".encode()).hexdigest()[:40]
        return None

    def verify_transaction(self, tx):
        from .wallet import Wallet
        tx_hash = tx.calculate_hash()
        
        if tx.principal_type == "WALLET":
            # Verify wallet signature
            public_key = tx.auth.get("public_key")
            signature = tx.auth.get("wallet_signature")
            if not public_key or not signature:
                print("Missing public key or signature")
                return False
            
            # Special case for System account (admin)
            if tx.principal_id == "System":
                # Just verify the signature is valid for System transactions
                if not Wallet.verify(tx_hash, signature, public_key):
                    print("System account signature verification failed")
                    return False
            else:
                # Verify address matches public key for normal wallets
                import hashlib
                import binascii
                pk_bytes = binascii.unhexlify(public_key)
                sha3_hash = hashlib.sha3_256(pk_bytes).digest()
                computed_addr = "0x" + binascii.hexlify(sha3_hash[-20:]).decode()
                if computed_addr != tx.principal_id:
                    print(f"Public key does not match address: expected {tx.principal_id}, got {computed_addr}")
                    return False
                    
                if not Wallet.verify(tx_hash, signature, public_key):
                    print("Signature verification failed")
                    return False
                
        # TODO: Add APP/USER verification logic
        
        
        return True

    def verify_block(self, block):
        from .wallet import Wallet
        
        # 1. Check Validator Stake
        if not block.validator:
            print("Block missing validator")
            return False
            
        account = self.storage.get_account(block.validator)
        if not account or account["balance"] < 1000:
            print(f"Validator {block.validator} has insufficient stake: {account['balance'] if account else 0}")
            return False
            
        # 2. Verify Signature (basic check)
        # For a full PoS implementation, we'd verify the block signature here
        # For now, just checking stake is sufficient
        
        return True

    def _ensure_account(self, address):
        if not self.storage.get_account(address):
            self.storage.save_account(address, {"balance": 0, "code": None, "storage": {}, "owner_app": None})

    def _execute_transfer(self, sender, receiver, payload):
        amount = payload.get("amount", 0)
        self._ensure_account(sender)
        self._ensure_account(receiver)

        sender_acc = self.state[sender]
        receiver_acc = self.state[receiver]

        if sender_acc["balance"] < amount:
            raise Exception(f"Insufficient balance for {sender}")

        sender_acc["balance"] -= amount
        receiver_acc["balance"] += amount
        
        self.state[sender] = sender_acc
        self.state[receiver] = receiver_acc
        print(f"Transfer: {amount} from {sender[:10]}... to {receiver[:10]}...")

    def _execute_deploy(self, sender, payload, msg_app, timestamp, gas_limit=None):
        code = payload.get("code")
        if not code:
            raise Exception("No code provided for deployment")
        
        # Generate contract address DETERMINISTICALLY
        import hashlib
        # Use sender + code + timestamp to ensure uniqueness but predictability
        contract_addr = "0x" + hashlib.sha256(f"{sender}{code}{timestamp}".encode()).hexdigest()[:40]
        
        self._ensure_account(contract_addr)
        contract_acc = self.state[contract_addr]
        contract_acc["code"] = code
        contract_acc["owner_app"] = msg_app
        
        # Run Contract Initialization (Global variables, Maps)
        from sol.bytecode import VirtualMachine, from_hex
        if isinstance(code, str):
             bytecode = from_hex(code)
        else:
             bytecode = code
             
        vm = VirtualMachine(bytecode, address=contract_addr, owner_app=msg_app)
        if gas_limit:
            vm.gas_limit = gas_limit
        vm.run_contract_initialization()
        
        # Run Constructor if exists
        # Extract args from payload
        args = payload.get("args", [])
        try:
            # Check if constructor exists in bytecode (by looking for FUNC_START __constructor__)
            # The VM doesn't expose a simple "has function" check easily without parsing bytecode again or checking jump table if built.
            # But call_function raises exception if not found.
            # Let's try to call it.
            print(f"Initializing contract {contract_addr} with args: {args}")
            vm.call_function("__constructor__", args, wallet=sender)
        except Exception as e:
            # If it's just "Function not found", that's fine (no constructor)
            if "Function '__constructor__' not found" not in str(e):
                 # If it failed for other reasons (revert), we should probably fail deployment?
                 # For now, let's print warning but allow deployment (or maybe re-raise?)
                 # Solidity reverts deployment if constructor fails. Let's re-raise.
                 if "not found" in str(e):
                     pass # No constructor, ignore
                 else:
                     raise e

        contract_acc["storage"] = vm.store
        
        self.state[contract_addr] = contract_acc
        
        # Log deployment with deployer info
        if msg_app:
            print(f"Deployed contract at {contract_addr} (Deployed by App: {msg_app})")
        else:
            print(f"Deployed contract at {contract_addr} (Deployed by Wallet: {sender})")
        return contract_addr

    def _execute_call(self, sender, payload, msg_sender, msg_app, gas_limit=None):
        contract_addr = payload.get("contract")
        method = payload.get("method")
        args = payload.get("args", [])

        if contract_addr not in self.state or not self.state[contract_addr]["code"]:
            raise Exception(f"Contract not found at {contract_addr}")

        from sol.bytecode import VirtualMachine, from_hex, Principal
        
        contract_acc = self.state[contract_addr]
        code = contract_acc["code"]
        if isinstance(code, str):
             bytecode = from_hex(code)
        else:
             bytecode = code

        vm = VirtualMachine(bytecode, address=contract_addr, owner_app=contract_acc.get("owner_app"))
        if gas_limit:
             vm.gas_limit = gas_limit
        
        # Load storage
        vm.store = contract_acc["storage"]
        
        # Set Context
        # vm.msg_sender = msg_sender # Principal object passed from execute_block
        # vm.msg_app = msg_app       # app hash
        vm.msg_sender = msg_sender
        vm.msg_app = msg_app
        vm.sender = sender         # effective address (id)
        
        print(f"Calling {method} on {contract_addr}...")
        vm.call_function(method, args, wallet=msg_sender)
        
        # Save storage back
        contract_acc["storage"] = vm.store
        self.state[contract_addr] = contract_acc
        print(f"Call finished. Storage updated. Events: {len(vm.events)}")
        return vm.events
    
    def _execute_data(self, sender, payload):
        """Execute DATA transaction - store arbitrary data"""
        key = payload.get("key")
        data = payload.get("data")
        
        if not key:
            raise Exception("DATA transaction requires 'key' field")
        
        # Store data in sender's account storage
        self._ensure_account(sender)
        sender_acc = self.state[sender]
        
        # Initialize data storage if needed
        if "data" not in sender_acc["storage"]:
            sender_acc["storage"]["data"] = {}
        
        sender_acc["storage"]["data"][key] = data
        self.state[sender] = sender_acc
        
        print(f"Stored data: key='{key}', size={len(str(data))} bytes")
    
    def get_data(self, address, key):
        """Retrieve stored data from an address"""
        if address not in self.state:
            return None
        
        account = self.state[address]
        if "data" not in account["storage"]:
            return None
        
        return account["storage"]["data"].get(key)
    
    def _execute_admin_fund(self, sender, payload):
        """Execute ADMIN_FUND transaction - super admin funding"""
        # Validate sender is System account
        if sender != "System":
            raise Exception("ADMIN_FUND can only be executed by System account")
        
        target_address = payload.get("target")
        amount = payload.get("amount", 0)
        
        if not target_address:
            raise Exception("ADMIN_FUND transaction requires 'target' field")
        
        if amount <= 0:
            raise Exception("Amount must be positive")
        
        # Ensure both accounts exist
        self._ensure_account(sender)
        self._ensure_account(target_address)
        
        system_acc = self.state[sender]
        target_acc = self.state[target_address]
        
        # Check System account has sufficient balance
        if system_acc["balance"] < amount:
            raise Exception(f"Insufficient balance in System account: {system_acc['balance']}")
        
        # Transfer funds
        system_acc["balance"] -= amount
        target_acc["balance"] += amount
        
        self.state[sender] = system_acc
        self.state[target_address] = target_acc
        
        print(f"Admin Fund: {amount} from System to {target_address[:10]}...")


    def execute_call_readonly(self, contract_addr, method, args, sender=None, gas_limit=None):
        """Execute a contract call without modifying state (read-only)."""
        if contract_addr not in self.state or not self.state[contract_addr]["code"]:
            raise Exception(f"Contract not found at {contract_addr}")

        from sol.bytecode import VirtualMachine, from_hex, Principal
        import copy

        code = self.state[contract_addr]["code"]
        if isinstance(code, str):
             bytecode = from_hex(code)
        else:
             bytecode = code

        # Create VM
        vm = VirtualMachine(bytecode, address=contract_addr, owner_app=self.state[contract_addr].get("owner_app"))
        if gas_limit:
             vm.gas_limit = gas_limit
        
        # Load storage (copy to avoid modification)
        vm.store = copy.deepcopy(self.state[contract_addr]["storage"])
        
        # Set Context
        if sender:
             vm.msg_sender = Principal("WALLET", sender)
             vm.sender = sender
        else:
             vm.msg_sender = Principal("WALLET", "0x0000000000000000000000000000000000000000")
             vm.sender = "0x0000000000000000000000000000000000000000"

        return vm.call_function(method, args, wallet=vm.msg_sender)

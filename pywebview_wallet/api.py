"""
RapidChain Wallet API
Python API exposed to JavaScript via PyWebView js_api bridge
"""
import sys
import os
import json
import traceback
from datetime import datetime

# Add parent directory to import wallet_client
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from wallet_client import WalletClient
from chain.wallet import Wallet


class WalletAPI:
    """
    API class that exposes Python methods to JavaScript.
    All public methods are callable from JS via window.pywebview.api.method_name()
    """
    
    def __init__(self):
        self.client = WalletClient()
        self._window = None  # Set by main.py after window creation
        self._bridge = None  # Set by main.py for external app connections
        self.admin_wallet = None
        self.admin_unlocked = False
    
    # ==================== DAPP CONNECTION ====================
    
    def get_pending_requests(self):
        """Get pending connection/signing requests from external apps."""
        if not self._bridge:
            return {'success': False, 'error': 'Bridge not initialized'}
        
        requests = self._bridge.get_pending_requests()
        return {'success': True, 'requests': requests}
    
    def approve_connection(self, request_id):
        """Approve a connection request from an external app."""
        if not self._bridge:
            return {'success': False, 'error': 'Bridge not initialized'}
        
        result = self._bridge.approve_request(request_id)
        return {'success': result}
    
    def reject_connection(self, request_id):
        """Reject a connection request."""
        if not self._bridge:
            return {'success': False, 'error': 'Bridge not initialized'}
        
        result = self._bridge.reject_request(request_id)
        return {'success': result}
    
    def approve_transaction(self, request_id):
        """Approve and execute a transaction signing request."""
        if not self._bridge:
            return {'success': False, 'error': 'Bridge not initialized'}
        
        # Find the request
        from bridge import get_bridge_state
        state = get_bridge_state()
        
        request = None
        for req in state["pending_requests"]:
            if req["id"] == request_id and req["status"] == "pending":
                request = req
                break
        
        if not request:
            return {'success': False, 'error': 'Request not found'}
        
        try:
            # Execute the transaction
            data = request.get("data", {})
            tx_type = data.get("type", "CALL")
            
            if tx_type == "CALL":
                result = self.exec_contract(
                    data.get("contract"),
                    data.get("method"),
                    data.get("args", [])
                )
            elif tx_type == "TRANSFER":
                result = self.transfer(data.get("to"), data.get("amount"))
            else:
                result = {'success': False, 'error': f'Unknown transaction type: {tx_type}'}
            
            # Update request status
            self._bridge.approve_request(request_id, result)
            return result
            
        except Exception as e:
            self._bridge.reject_request(request_id, str(e))
            return {'success': False, 'error': str(e)}
    
    def reject_transaction(self, request_id):
        """Reject a transaction signing request."""
        if not self._bridge:
            return {'success': False, 'error': 'Bridge not initialized'}
        
        result = self._bridge.reject_request(request_id, "User rejected transaction")
        return {'success': result}
    
    def get_connected_apps(self):
        """Get list of connected apps."""
        from bridge import get_bridge_state
        state = get_bridge_state()
        apps = []
        for origin, data in state["connected_apps"].items():
            apps.append({
                "origin": origin,
                "app_name": data.get("app_name"),
                "connected_at": data.get("connected_at"),
                "address": data.get("address")
            })
        return {'success': True, 'apps': apps}
    
    def disconnect_app(self, origin):
        """Disconnect an app."""
        from bridge import get_bridge_state
        state = get_bridge_state()
        if origin in state["connected_apps"]:
            del state["connected_apps"][origin]
        return {'success': True}
    
    def check_wallet_exists(self):
        """Check if a wallet file exists."""
        try:
            return self.client.load_wallet()
        except:
            return False
    
    def create_wallet(self):
        """Create a new wallet and return mnemonic + address."""
        try:
            result = self.client.create_wallet()
            return {
                'success': True,
                'mnemonic': result['mnemonic'],
                'address': result['address']
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def restore_wallet(self, mnemonic):
        """Restore wallet from mnemonic phrase."""
        try:
            result = self.client.restore_wallet(mnemonic)
            return {
                'success': True,
                'address': result['address']
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_wallet_info(self):
        """Get wallet address and balance."""
        try:
            if not self.client.wallet:
                self.client.load_wallet()
            
            if not self.client.wallet:
                return {'success': False, 'error': 'No wallet loaded'}
            
            info = self.client.get_info()
            return {
                'success': True,
                'address': info['address'],
                'balance': info['balance'],
                'nonce': info['nonce']
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def transfer(self, receiver, amount):
        """Send coins to another address."""
        try:
            if not self.client.wallet:
                self.client.load_wallet()
            
            result = self.client.transfer(receiver, float(amount))
            return result
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    # ==================== CONTRACT OPERATIONS ====================
    
    def deploy_contract(self, code, name, constructor_args=None, as_app=None, app_key=None):
        """Deploy a smart contract."""
        try:
            if not self.client.wallet:
                self.client.load_wallet()
            
            args = json.loads(constructor_args) if constructor_args else None
            result = self.client.deploy_contract(code, as_app=as_app, app_private_key=app_key, args=args)
            
            if result['success'] and name:
                # Save contract alias
                self.client.save_deployed_contract(name, result.get('contract_address', 'pending'))
            
            return result
        except Exception as e:
            traceback.print_exc()
            return {'success': False, 'error': str(e)}

    def save_contract(self, name, address):
        """Save an existing contract manually."""
        try:
            self.client.save_deployed_contract(name, address)
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def call_contract(self, contract, method, args):
        """Call a contract method (read-only)."""
        try:
            if not self.client.wallet:
                self.client.load_wallet()
            
            parsed_args = json.loads(args) if isinstance(args, str) else args
            result = self.client.call_contract(contract, method, parsed_args)
            return {'success': True, 'result': result}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def exec_contract(self, contract, method, args):
        """Execute a contract transaction (state-changing)."""
        try:
            if not self.client.wallet:
                self.client.load_wallet()
            
            parsed_args = json.loads(args) if isinstance(args, str) else args
            result = self.client.exec_contract(contract, method, parsed_args)
            return result
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_contract_abi(self, address):
        """Get the ABI of a deployed contract."""
        try:
            abi = self.client.get_contract_abi(address)
            return {'success': True, 'abi': abi}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_deployed_contracts(self):
        """Get list of saved contract aliases."""
        try:
            contracts = self.client.get_deployed_contracts()
            return {'success': True, 'contracts': contracts}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    # ==================== EXPLORER ====================
    
    def get_latest_block(self):
        """Get the latest block."""
        try:
            block = self.client.get_latest_block()
            if not block:
                return {'success': False, 'error': 'Could not fetch latest block'}
            
            return {
                'success': True,
                'block': self._serialize_block(block)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_block(self, identifier):
        """Get block by hash or index."""
        try:
            # Try as integer first
            try:
                identifier = int(identifier)
            except:
                pass
            
            block = self.client.get_block(identifier)
            if not block:
                return {'success': False, 'error': 'Block not found'}
            
            return {
                'success': True,
                'block': self._serialize_block(block)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_latest_blocks(self, count=10):
        """Get the most recent blocks."""
        try:
            latest = self.client.get_latest_block()
            if not latest:
                return {'success': True, 'blocks': []}
            
            blocks = []
            start = latest.index
            end = max(0, start - count + 1)
            
            for i in range(start, end - 1, -1):
                block = self.client.get_block(i)
                if block:
                    blocks.append(self._serialize_block(block))
            
            return {'success': True, 'blocks': blocks}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_transaction(self, tx_hash):
        """Get transaction by hash."""
        try:
            # 1. Try direct lookup
            tx = self.client.get_transaction(tx_hash)
            if tx and tx.hash:
                 return {
                    'success': True,
                    'transaction': self._serialize_transaction(tx)
                }

            # 2. Fallback: Scan recent blocks (up to 1000)
            print(f"Transaction {tx_hash} not found via direct lookup. Scanning blocks...")
            latest = self.client.get_latest_block()
            if not latest:
                print("No latest block found")
                return {'success': False, 'error': 'Transaction not found'}
            
            start = latest.index
            # Scan deeper - up to 1000 blocks or to genesis
            end = max(0, start - 1000)
            
            print(f"Scanning from block {start} down to {end}")
            
            target_hash = tx_hash.lower() if tx_hash else ""
            
            for i in range(start, end - 1, -1):
                block = self.client.get_block(i)
                if not block:
                    continue
                
                # Check transactions in this block
                txs = json.loads(block.transactions_json) if block.transactions_json else []
                print(f"Checking block {i}, found {len(txs)} txs")
                for tx_data in txs:
                    current_hash = tx_data.get('hash', '').lower()
                    print(f" - Block {i} Tx: {current_hash}")
                    if current_hash == target_hash:
                        print(f"FOUND transaction at block {i}")
                        
                        # Enhance with block data
                        tx_data['block_index'] = block.index
                        tx_data['timestamp'] = block.timestamp
                        
                        return {
                            'success': True,
                            'transaction': tx_data
                        }

            return {'success': False, 'error': 'Transaction not found'}
        except Exception as e:
            traceback.print_exc()
            return {'success': False, 'error': str(e)}
    
    def get_address(self, address):
        """Get account information for an address."""
        try:
            account = self.client.get_account(address)
            if not account:
                return {
                    'success': True,
                    'account': {
                        'address': address,
                        'balance': 0,
                        'nonce': 0,
                        'is_contract': False,
                        'data': None
                    }
                }
            
            data = None
            is_contract = False
            if account.data:
                try:
                    data = json.loads(account.data)
                    is_contract = bool(data.get('code'))
                except:
                    pass
            
            return {
                'success': True,
                'account': {
                    'address': address,
                    'balance': account.balance,
                    'nonce': account.nonce,
                    'is_contract': is_contract,
                    'data': data
                }
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_my_transactions(self, limit=20, scan_depth=50):
        """Get transactions for the current wallet."""
        try:
            if not self.client.wallet:
                self.client.load_wallet()
            
            if not self.client.wallet:
                return {'success': False, 'error': 'No wallet loaded'}
            
            my_addr = self.client.wallet.address
            latest = self.client.get_latest_block()
            
            if not latest:
                return {'success': True, 'transactions': []}
            
            transactions = []
            start = latest.index
            end = max(0, start - scan_depth)  # Scan limited blocks
            
            for i in range(start, end - 1, -1):
                block = self.client.get_block(i)
                if not block:
                    continue
                
                txs = json.loads(block.transactions_json)
                for tx in txs:
                    if tx.get('principal_id') == my_addr:
                        tx['block_index'] = block.index
                        tx['timestamp'] = block.timestamp
                        tx['direction'] = 'OUT'
                        transactions.append(tx)
                        
                        if len(transactions) >= limit:
                            break
                
                if len(transactions) >= limit:
                    break
            
            return {'success': True, 'transactions': transactions}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    # ==================== TOKENS & NFTs ====================
    
    def get_token_balance(self, token_address, owner=None):
        """Get ERC20 token balance."""
        try:
            if not self.client.wallet:
                self.client.load_wallet()
            
            balance = self.client.get_token_balance(token_address, owner)
            return {'success': True, 'balance': balance}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def transfer_token(self, token_address, receiver, amount):
        """Transfer ERC20 tokens."""
        try:
            if not self.client.wallet:
                self.client.load_wallet()
            
            result = self.client.transfer_token(token_address, receiver, int(amount))
            return result
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_nft_balance(self, nft_address, owner=None):
        """Get NFT balance (count)."""
        try:
            if not self.client.wallet:
                self.client.load_wallet()
            
            balance = self.client.get_nft_balance(nft_address, owner)
            return {'success': True, 'balance': balance}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_nft_metadata(self, nft_address, token_id):
        """Get NFT metadata."""
        try:
            metadata = self.client.get_nft_metadata(nft_address, int(token_id))
            return {'success': True, 'metadata': metadata}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def transfer_nft(self, nft_address, receiver, token_id):
        """Transfer an NFT."""
        try:
            if not self.client.wallet:
                self.client.load_wallet()
            
            result = self.client.transfer_nft(nft_address, receiver, int(token_id))
            return result
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_known_contracts(self):
        """Get list of known token/NFT contracts."""
        try:
            contracts = self.client.get_known_contracts()
            
            # Flatten dictionary into list for frontend
            contract_list = []
            
            for c in contracts.get("tokens", []):
                c['type'] = 'ERC20'
                contract_list.append(c)
                
            for c in contracts.get("nfts", []):
                c['type'] = 'ERC721'
                contract_list.append(c)
                
            for c in contracts.get("other", []):
                c['type'] = 'other'
                contract_list.append(c)
                
            return {'success': True, 'contracts': contract_list}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def add_known_contract(self, address, name, type="other"):
        """Add a contract to the known list."""
        try:
            result = self.client.add_known_contract(address, name, type)
            return {'success': result}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    # ==================== DATA STORAGE ====================
    
    def store_data(self, key, value):
        """Store data on-chain."""
        try:
            if not self.client.wallet:
                self.client.load_wallet()
            
            result = self.client.store_data(key, value)
            return result
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_data(self, key, address=None):
        """Retrieve stored data."""
        try:
            if not self.client.wallet:
                self.client.load_wallet()
            
            value = self.client.get_data(key, address)
            return {'success': True, 'value': value}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_data_keys(self):
        """Get list of saved data keys."""
        try:
            keys = self.client.get_data_keys()
            return {'success': True, 'keys': keys}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    # ==================== ADMIN ====================
    
    def admin_unlock(self, mnemonic):
        """Unlock admin panel with system mnemonic."""
        try:
            self.admin_wallet = self.client.load_admin_wallet(mnemonic)
            self.admin_unlocked = True
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def admin_lock(self):
        """Lock admin panel."""
        self.admin_wallet = None
        self.admin_unlocked = False
        return {'success': True}
    
    def admin_is_unlocked(self):
        """Check if admin is unlocked."""
        return {'unlocked': self.admin_unlocked}
    
    def admin_get_system_balance(self):
        """Get system account balance."""
        try:
            balance = self.client.get_system_balance()
            return {'success': True, 'balance': balance}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def admin_fund_wallet(self, target, amount):
        """Fund a wallet from system account."""
        try:
            if not self.admin_unlocked or not self.admin_wallet:
                return {'success': False, 'error': 'Admin not unlocked'}
            
            result = self.client.admin_fund_wallet(self.admin_wallet, target, float(amount))
            return result
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    # ==================== HELPERS ====================
    
    def _serialize_block(self, block):
        """Convert block protobuf to dict."""
        txs = json.loads(block.transactions_json) if block.transactions_json else []
        return {
            'index': block.index,
            'hash': block.hash,
            'previous_hash': block.previous_hash,
            'timestamp': block.timestamp,
            'validator': block.validator,
            'tx_count': len(txs),
            'transactions': txs
        }
    
    def _serialize_transaction(self, tx):
        """Convert transaction protobuf to dict."""
        events = []
        if tx.events:
            for e in tx.events:
                events.append({
                    'contract_address': e.contract_address,
                    'event_name': e.event_name,
                    'args': json.loads(e.args_json) if e.args_json else {}
                })
        
        result = {
            'hash': tx.hash,
            'type': tx.type,
            'principal_id': tx.principal_id,
            'timestamp': tx.timestamp,
            'block_index': tx.block_index,
            'status': tx.status,
            'error': tx.error,
            'payload': json.loads(tx.payload_json) if tx.payload_json else {},
            'events': events
        }
        
        # Calculate contract address for DEPLOY transactions
        
        # Use node-provided contract address if available, otherwise calculate fallback
        if hasattr(tx, 'contract_address') and tx.contract_address:
            result['contract_address'] = tx.contract_address
        elif tx.type == "DEPLOY" and tx.payload_json:
            import hashlib
            payload = json.loads(tx.payload_json)
            code = payload.get("code", "")
            # Match blockchain.py logic: sender + code + timestamp
            contract_addr = "0x" + hashlib.sha256(f"{tx.principal_id}{code}{tx.timestamp}".encode()).hexdigest()[:40]
            result['contract_address'] = contract_addr
        
        return result


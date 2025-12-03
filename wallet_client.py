"""
Wallet Client - Core logic for wallet operations
Shared between CLI and GUI interfaces
"""
import json
import time
import grpc
from chain.wallet import Wallet
from chain.transaction import Transaction
from protos import miner_pb2
from protos import miner_pb2_grpc
from sol.lexer import Lexer
from sol.lang_ast import Parser
from sol.compiler import Compiler
from sol.bytecode import to_hex, decode_numerical_bytecode, encode_hex_bytecode

class WalletClient:
    def __init__(self, node_address="localhost:50051", wallet_file="wallet.json"):
        self.node_address = node_address
        self.wallet_file = wallet_file
        self.wallet = None
        self.app_wallets = {}  # Store app wallets by app_id
        
    def get_stub(self):
        """Get gRPC stub for node communication"""
        channel = grpc.insecure_channel(self.node_address)
        return miner_pb2_grpc.MinerServiceStub(channel)
    
    def get_contract_abi(self, address):
        """
        Decompiles the contract bytecode at the given address to reconstruct its ABI.
        Returns a list of function dictionaries:
        [{'name': 'transfer', 'params': ['address to', 'uint256 amount'], 'view': False, 'payable': False}, ...]
        """
        try:
            stub = self.get_stub()
            resp = stub.GetState(miner_pb2.GetStateRequest(address=address))
            if not resp.exists or not resp.data:
                return None
                
            # The node returns the state as JSON, we need the 'code' field
            # But wait, GetState returns a StateResponse. 
            # If it's a contract, the data field might be the JSON representation of the account?
            # Let's check how GetState is implemented or used.
            # In node.py: return miner_pb2.StateResponse(exists=True, data=json.dumps(account))
            account = json.loads(resp.data)
            code_hex = account.get("code")
            if not code_hex:
                return []
                
            # Decompile
            bytecode = encode_hex_bytecode(code_hex)
            instructions = decode_numerical_bytecode(bytecode)
            
            functions = []
            current_func = None
            
            for op in instructions:
                opcode = op[0]
                args = op[1:]
                
                if opcode == "FUNC_START":
                    current_func = {
                        "name": args[0],
                        "params": [],
                        "view": False,
                        "payable": False
                    }
                    functions.append(current_func)
                elif opcode == "PARAM":
                    # args: [name, type]
                    if current_func:
                        current_func["params"].append(f"{args[1]} {args[0]}")
                elif opcode == "SET_MUTABILITY":
                    # args: [is_view]
                    if current_func and args[0]:
                        current_func["view"] = True
                elif opcode == "SET_PAYABLE":
                    # args: [is_payable]
                    if current_func and args[0]:
                        current_func["payable"] = True
                elif opcode == "FUNC_END":
                    current_func = None
                    
            return functions
            
        except Exception as e:
            print(f"Error getting ABI: {e}")
            return []
    
    def create_wallet(self):
        """Create a new wallet"""
        self.wallet = Wallet()
        self._save_wallet()
        return {
            "address": self.wallet.address,
            "mnemonic": self.wallet.mnemonic,
            "public_key": self.wallet.public_key_hex
        }
    
    def restore_wallet(self, mnemonic):
        """Restore wallet from mnemonic"""
        self.wallet = Wallet(mnemonic)
        self._save_wallet()
        return {
            "address": self.wallet.address,
            "public_key": self.wallet.public_key_hex
        }
    
    def load_wallet(self):
        """Load wallet from file"""
        try:
            with open(self.wallet_file, "r") as f:
                data = json.load(f)
                self.wallet = Wallet(data["mnemonic"])
                # Load app wallets if any
                if "app_wallets" in data:
                    for app_id, mnemonic in data["app_wallets"].items():
                        self.app_wallets[app_id] = Wallet(mnemonic)
                return True
        except FileNotFoundError:
            return False
    
    def _save_wallet(self):
        """Save wallet to file"""
        data = {
            "address": self.wallet.address,
            "mnemonic": self.wallet.mnemonic,
            "public_key": self.wallet.public_key_hex,
            "app_wallets": {app_id: w.mnemonic for app_id, w in self.app_wallets.items()}
        }
        with open(self.wallet_file, "w") as f:
            json.dump(data, f, indent=2)
    
    def get_info(self):
        """Get wallet info and balance"""
        if not self.wallet:
            raise Exception("No wallet loaded")
        
        stub = self.get_stub()
        req = miner_pb2.GetStateRequest(address=self.wallet.address)
        response = stub.GetState(req)
        
        return {
            "address": self.wallet.address,
            "balance": response.balance,
            "nonce": response.nonce,
            "exists": response.exists
        }

    def get_account(self, address):
        """Get account state"""
        stub = self.get_stub()
        req = miner_pb2.GetStateRequest(address=address)
        try:
            return stub.GetState(req)
        except Exception:
            return None
    
    def transfer(self, receiver, amount):
        """Send native coins"""
        if not self.wallet:
            raise Exception("No wallet loaded")
        
        tx = Transaction(
            "WALLET",
            self.wallet.address,
            None,
            "TRANSFER",
            {"receiver": receiver, "amount": amount}
        )
        tx.sign_wallet(self.wallet)
        
        stub = self.get_stub()
        req = miner_pb2.TransactionRequest(
            principal_type=tx.principal_type,
            principal_id=tx.principal_id,
            app_id=tx.app_id if tx.app_id else "",
            type=tx.type,
            payload_json=json.dumps(tx.payload),
            auth_json=json.dumps(tx.auth),
            timestamp=tx.timestamp
        )
        
        response = stub.SubmitTransaction(req)
        return {
            "success": response.success,
            "message": response.message,
            "tx_hash": tx.calculate_hash()
        }
    
    def call_contract(self, contract, method, args, sender=None):
        """Call a smart contract (read-only)"""
        if not self.wallet and not sender:
            raise Exception("No wallet loaded")
        
        stub = self.get_stub()
        req = miner_pb2.CallRequest(
            contract_address=contract,  # Fixed: was 'contract'
            method=method,
            args_json=json.dumps(args),
            sender=sender if sender else self.wallet.address
        )
        
        response = stub.Call(req)
        if response.success:
            return json.loads(response.result_json) if response.result_json else None
        else:
            raise Exception(response.error)
    
    def prepare_contract_tx(self, contract, method, args):
        """Prepare a transaction object without sending it"""
        if not self.wallet:
            raise Exception("No wallet loaded")
        
        return Transaction(
            "WALLET",
            self.wallet.address,
            None,
            "CALL",
            {
                "contract": contract,
                "method": method,
                "args": args
            }
        )

    def submit_transaction(self, tx):
        """Sign and submit a transaction"""
        if not self.wallet:
            raise Exception("No wallet loaded")
            
        # Sign if needed (re-signing is fine)
        tx.sign_wallet(self.wallet)
        
        stub = self.get_stub()
        req = miner_pb2.TransactionRequest(
            principal_type=tx.principal_type,
            principal_id=tx.principal_id,
            app_id=tx.app_id if tx.app_id else "",
            type=tx.type,
            payload_json=json.dumps(tx.payload),
            auth_json=json.dumps(tx.auth),
            timestamp=tx.timestamp
        )
        
        response = stub.SubmitTransaction(req)
        return {
            "success": response.success,
            "message": response.message,
            "tx_hash": tx.calculate_hash()
        }

    def exec_contract(self, contract, method, args):
        """Execute a smart contract transaction (state-changing)"""
        tx = self.prepare_contract_tx(contract, method, args)
        return self.submit_transaction(tx)

    # Alias for compatibility
    execute_contract = exec_contract
    
    def deploy_contract(self, code, as_app=None, app_private_key=None, args=None):
        """Deploy a smart contract"""
        if not self.wallet:
            raise Exception("No wallet loaded")
        
        try:
            # Compile the code
            tokens = Lexer(code).tokenize()
            ast = Parser(tokens).parse()
            bytecode = Compiler(ast).compile()
            hex_code = to_hex(bytecode)
        except Exception as e:
            return {"success": False, "message": f"Compilation Error: {e}", "tx_hash": None}
        
        payload = {"code": hex_code}
        if args:
            payload["args"] = args

        # Determine principal
        if as_app:
            # Deploy as APP
            if app_private_key:
                app_wallet = Wallet(app_private_key) 
            else:
                if as_app not in self.app_wallets:
                    self.app_wallets[as_app] = Wallet()
                    self._save_wallet()
                app_wallet = self.app_wallets[as_app]
            
            tx = Transaction(
                "APP",
                app_wallet.address,
                as_app,
                "DEPLOY",
                payload
            )
            tx.sign_app(app_wallet)
            sender_addr = app_wallet.address
        else:
            # Deploy as WALLET
            tx = Transaction(
                "WALLET",
                self.wallet.address,
                None,
                "DEPLOY",
                payload
            )
            tx.sign_wallet(self.wallet)
            sender_addr = self.wallet.address
        
        stub = self.get_stub()
        req = miner_pb2.TransactionRequest(
            principal_type=tx.principal_type,
            principal_id=tx.principal_id,
            app_id=tx.app_id if tx.app_id else "",
            type=tx.type,
            payload_json=json.dumps(tx.payload),
            auth_json=json.dumps(tx.auth),
            timestamp=tx.timestamp
        )
        
        response = stub.SubmitTransaction(req)
        
        # Predict Address
        import hashlib
        # Must match blockchain.py logic: sender + code + timestamp
        # Note: blockchain.py uses sender_address (which is principal_id for WALLET, or hash for APP)
        # Wait, blockchain.py uses sender_address passed to _execute_deploy
        # In execute_block:
        # sender_id = get_principal_hash(...)
        # sender_address = msg_sender.id (which is sender_id)
        # For WALLET: sender_id = principal_id (address)
        # For APP: sender_id = hash("APP:" + principal_id)
        
        # We need to replicate get_principal_hash logic here to be accurate
        effective_sender = sender_addr
        if tx.principal_type == "APP":
             effective_sender = "0x" + hashlib.sha256(f"APP:{sender_addr}".encode()).hexdigest()[:40]
        
        contract_addr = "0x" + hashlib.sha256(f"{effective_sender}{hex_code}{tx.timestamp}".encode()).hexdigest()[:40]
        
        return {
            "success": response.success,
            "message": response.message,
            "tx_hash": tx.calculate_hash(),
            "contract_address": contract_addr
        }

    def save_deployed_contract(self, alias, address):
        """Save a deployed contract to history"""
        history = self.get_deployed_contracts()
        # Check if alias exists, update if so, or append
        # We'll use a list to keep order
        
        # Remove existing with same alias or address to avoid dupes
        history = [h for h in history if h['alias'] != alias and h['address'] != address]
        
        history.append({
            "alias": alias,
            "address": address,
            "timestamp": int(time.time())
        })
        
        with open("history.json", "w") as f:
            json.dump({"contracts": history}, f, indent=2)

    def get_deployed_contracts(self):
        """Get list of deployed contracts"""
        try:
            with open("history.json", "r") as f:
                data = json.load(f)
                return data.get("contracts", [])
        except FileNotFoundError:
            return []

    def save_data_key(self, key):
        """Save a data key to history"""
        try:
            with open("history.json", "r") as f:
                data = json.load(f)
        except FileNotFoundError:
            data = {"contracts": [], "data_keys": []}
            
        keys = data.get("data_keys", [])
        if key not in keys:
            keys.append(key)
            data["data_keys"] = keys
            with open("history.json", "w") as f:
                json.dump(data, f, indent=2)

    def get_data_keys(self):
        """Get list of used data keys"""
        try:
            with open("history.json", "r") as f:
                data = json.load(f)
                return data.get("data_keys", [])
        except FileNotFoundError:
            return []
    
    def store_data(self, key, data):
        """Store data on-chain via DATA transaction"""
        self.save_data_key(key) # Auto-save key
        if not self.wallet:
            raise Exception("No wallet loaded")
        
        tx = Transaction(
            "WALLET",
            self.wallet.address,
            None,
            "DATA",
            {"key": key, "data": data}
        )
        tx.sign_wallet(self.wallet)
        
        stub = self.get_stub()
        req = miner_pb2.TransactionRequest(
            principal_type=tx.principal_type,
            principal_id=tx.principal_id,
            app_id=tx.app_id if tx.app_id else "",
            type=tx.type,
            payload_json=json.dumps(tx.payload),
            auth_json=json.dumps(tx.auth),
            timestamp=tx.timestamp
        )
        
        response = stub.SubmitTransaction(req)
        return {
            "success": response.success,
            "message": response.message,
            "tx_hash": tx.calculate_hash()
        }
    
    def get_data(self, key, address=None):
        """Retrieve stored data from blockchain"""
        if not address:
            if not self.wallet:
                raise Exception("No wallet loaded")
            address = self.wallet.address
        
        try:
            stub = self.get_stub()
            resp = stub.GetData(miner_pb2.GetDataRequest(address=address, key=key))
            return resp.data if resp.exists else None
        except Exception as e:
            print(f"Error getting data: {e}")
            return None

    def get_block(self, hash_or_index):
        """Get block by hash or index"""
        stub = self.get_stub()
        req = miner_pb2.GetBlockRequest()
        
        if isinstance(hash_or_index, int) or (isinstance(hash_or_index, str) and hash_or_index.isdigit()):
            req.index = int(hash_or_index)
        else:
            req.hash = hash_or_index
            
        try:
            return stub.GetBlock(req)
        except Exception:
            return None

    def get_latest_block(self):
        """Get the latest block"""
        return self.get_block(-1)

    def get_transaction(self, tx_hash):
        """Get transaction by hash"""
        stub = self.get_stub()
        try:
            return stub.GetTransaction(miner_pb2.GetTransactionRequest(hash=tx_hash))
        except Exception:
            return None

    def subscribe_events(self, contract_address=None):
        """Subscribe to events (generator)"""
        stub = self.get_stub()
        req = miner_pb2.SubscribeEventsRequest(contract_address=contract_address if contract_address else "")
        return stub.SubscribeEvents(req)
    
    def get_token_balance(self, token_address, owner_address=None):
        """Get ERC20 token balance"""
        if not owner_address:
            if not self.wallet:
                raise Exception("No wallet loaded")
            owner_address = self.wallet.address
        
        try:
            result = self.call_contract(token_address, "balanceOf", [owner_address])
            return result if result is not None else 0
        except:
            return 0
    
    def get_nft_balance(self, nft_address, owner_address=None):
        """Get NFT balance (number of NFTs owned)"""
        if not owner_address:
            if not self.wallet:
                raise Exception("No wallet loaded")
            owner_address = self.wallet.address
        
        try:
            result = self.call_contract(nft_address, "balanceOf", [owner_address])
            return result if result is not None else 0
        except:
            return 0
    
    def get_nft_metadata(self, nft_address, token_id):
        """Get NFT metadata URI"""
        try:
            result = self.call_contract(nft_address, "tokenURI", [str(token_id)])
            return result if result else ""
        except:
            return ""
    
    def transfer_token(self, token_address, receiver, amount):
        """Transfer ERC20 tokens"""
        return self.exec_contract(token_address, "transfer", [receiver, amount])
    
    def transfer_nft(self, nft_address, receiver, token_id):
        """Transfer NFT"""
        if not self.wallet:
            raise Exception("No wallet loaded")
        return self.exec_contract(nft_address, "transferFrom", 
                                 [self.wallet.address, receiver, str(token_id)])
    
    def get_known_contracts(self):
        """Get list of known contracts (stored locally)"""
        try:
            with open("known_contracts.json", "r") as f:
                return json.load(f)
        except FileNotFoundError:
            return {
                "tokens": [],
                "nfts": [],
                "other": []
            }
    
    def add_known_contract(self, address, name, type="other"):
        """Add a contract to the known list"""
        contracts = self.get_known_contracts()
        
        if type == "token":
            if address not in [t["address"] for t in contracts["tokens"]]:
                contracts["tokens"].append({"address": address, "name": name})
        elif type == "nft":
            if address not in [n["address"] for n in contracts["nfts"]]:
                contracts["nfts"].append({"address": address, "name": name})
        else:
            if address not in [c["address"] for c in contracts["other"]]:
                contracts["other"].append({"address": address, "name": name})
        
        with open("known_contracts.json", "w") as f:
            json.dump(contracts, f, indent=2)
        
        return True
    
    def get_app_keys(self):
        """Get list of app IDs with keys"""
        return list(self.app_wallets.keys())
    
    def create_app_key(self, app_id):
        """Create a new key for an app"""
        if app_id in self.app_wallets:
            raise Exception(f"Key for {app_id} already exists")
        
        self.app_wallets[app_id] = Wallet()
        self._save_wallet()
        return {
            "app_id": app_id,
            "address": self.app_wallets[app_id].address,
            "public_key": self.app_wallets[app_id].public_key_hex
        }
    
    # ========== ADMIN METHODS ==========
    
    def load_admin_wallet(self, admin_mnemonic):
        """Load admin wallet (System account) from mnemonic"""
        admin_wallet = Wallet(admin_mnemonic)
        return admin_wallet
    
    def get_system_balance(self):
        """Get System account balance"""
        stub = self.get_stub()
        req = miner_pb2.GetStateRequest(address="System")
        try:
            response = stub.GetState(req)
            return response.balance if response.exists else 0
        except Exception as e:
            print(f"Error getting System balance: {e}")
            return 0
    
    def admin_fund_wallet(self, admin_wallet, target_address, amount):
        """Fund a wallet with coins from System account (admin only)"""
        if not admin_wallet:
            raise Exception("No admin wallet loaded")
        
        tx = Transaction(
            "WALLET",
            "System",  # Principal ID must be "System"
            None,
            "ADMIN_FUND",
            {"target": target_address, "amount": amount}
        )
        tx.sign_wallet(admin_wallet)
        
        stub = self.get_stub()
        req = miner_pb2.TransactionRequest(
            principal_type=tx.principal_type,
            principal_id=tx.principal_id,
            app_id=tx.app_id if tx.app_id else "",
            type=tx.type,
            payload_json=json.dumps(tx.payload),
            auth_json=json.dumps(tx.auth),
            timestamp=tx.timestamp
        )
        
        response = stub.SubmitTransaction(req)
        return {
            "success": response.success,
            "message": response.message,
            "tx_hash": tx.calculate_hash()
        }

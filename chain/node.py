import grpc
from concurrent import futures
import time
import json
import threading

from protos import miner_pb2
from protos import miner_pb2_grpc
from chain.transaction import Transaction
from chain.block import Block

class Node(miner_pb2_grpc.MinerServiceServicer):
    def __init__(self, blockchain, port=50051, peers=None):
        self.blockchain = blockchain
        self.port = port
        self.peers = peers or []
        self.server = None
        self.stop_event = threading.Event()

    def start(self):
        """Start the gRPC server."""
        self.server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
        miner_pb2_grpc.add_MinerServiceServicer_to_server(self, self.server)
        self.server.add_insecure_port(f'[::]:{self.port}')
        self.server.start()
        print(f"Node started on port {self.port}")

    def stop(self):
        """Stop the gRPC server."""
        if self.server:
            self.server.stop(0)
            print("Node stopped")

    def connect_to_peer(self, peer_address):
        """Add a peer to the list."""
        if peer_address not in self.peers and peer_address != f"localhost:{self.port}":
            self.peers.append(peer_address)
            print(f"Connected to peer: {peer_address}")

    # --- gRPC Service Implementations ---

    def SubmitTransaction(self, request, context):
        """Handle incoming transaction submission."""
        try:
            # Deserialize transaction
            tx = Transaction(
                request.principal_type,
                request.principal_id,
                request.app_id if request.app_id else None,
                request.type,
                json.loads(request.payload_json),
                json.loads(request.auth_json),
                timestamp=request.timestamp
            )
            
            # Verify and add to pending
            if self.blockchain.verify_transaction(tx):
                self.blockchain.pending_transactions.append(tx)
                print(f"Received valid transaction: {tx.calculate_hash()[:10]}...")
                return miner_pb2.Ack(success=True, message="Transaction accepted")
            else:
                print(f"Received invalid transaction")
                return miner_pb2.Ack(success=False, message="Invalid transaction")
        except Exception as e:
            print(f"Error processing transaction: {e}")
            return miner_pb2.Ack(success=False, message=str(e))

    def ProposeBlock(self, request, context):
        """Handle incoming block proposal."""
        try:
            # Deserialize block
            transactions = []
            tx_data_list = json.loads(request.transactions_json)
            for tx_data in tx_data_list:
                transactions.append(Transaction(
                    tx_data['principal_type'],
                    tx_data['principal_id'],
                    tx_data.get('app_id'),
                    tx_data['type'],
                    tx_data['payload'],
                    tx_data.get('auth', {}),
                    timestamp=tx_data.get('timestamp')
                ))
            
            new_block = Block(
                request.index,
                transactions,
                request.previous_hash,
                validator=request.validator,
                signature=request.signature
            )
            new_block.timestamp = request.timestamp
            new_block.hash = request.hash
            
            # Validate block (basic check for now)
            latest_block = self.blockchain.get_latest_block()
            if new_block.index != latest_block.index + 1:
                msg = f"Invalid block index. Expected {latest_block.index + 1}, got {new_block.index}"
                print(f"Node {self.port} rejected block: {msg}")
                return miner_pb2.Ack(success=False, message=msg)
            
            if new_block.previous_hash != latest_block.hash:
                msg = f"Invalid previous hash. Expected {latest_block.hash}, got {new_block.previous_hash}"
                print(f"Node {self.port} rejected block: {msg}")
                return miner_pb2.Ack(success=False, message=msg)
                
            if new_block.calculate_hash() != new_block.hash:
                 msg = "Invalid block hash"
                 print(f"Node {self.port} rejected block: {msg}")
                 return miner_pb2.Ack(success=False, message=msg)

            # Add to chain
            if not self.blockchain.verify_block(new_block):
                 msg = "Block verification failed (stake or signature)"
                 print(f"Node {self.port} rejected block: {msg}")
                 return miner_pb2.Ack(success=False, message=msg)

            self.blockchain.storage.save_block(new_block)
            self.blockchain.execute_block(new_block)
            self.blockchain.pending_transactions = [] # Clear mempool (simplification)
            
            print(f"Accepted block #{new_block.index} from peer")
            return miner_pb2.Ack(success=True, message="Block accepted")
            
        except Exception as e:
            print(f"Error processing block: {e}")
            return miner_pb2.Ack(success=False, message=str(e))

    def SyncChain(self, request, context):
        """Stream blocks starting from a given index."""
        current_idx = request.start_index
        latest_block = self.blockchain.get_latest_block()
        
        while current_idx <= latest_block.index:
            block = self.blockchain.storage.get_block(current_idx)
            if not block: break
            
            # Serialize transactions
            tx_list = []
            for tx in block.transactions:
                if hasattr(tx, 'to_dict'):
                    tx_data = tx.to_dict()
                else:
                    tx_data = {
                        "principal_type": tx.principal_type,
                        "principal_id": tx.principal_id,
                        "app_id": tx.app_id,
                        "type": tx.type,
                        "payload": tx.payload,
                        "auth": tx.auth,
                        "hash": tx.calculate_hash() if hasattr(tx, 'calculate_hash') else tx.get('hash')
                    }
                tx_list.append(tx_data)
            
            yield miner_pb2.BlockResponse(
                index=block.index,
                timestamp=block.timestamp,
                transactions_json=json.dumps(tx_list),
                previous_hash=block.previous_hash,
                hash=block.hash,
                nonce=0,
                validator=block.validator,
                signature=block.signature
            )
            yield miner_pb2.BlockResponse(
                index=block.index,
                timestamp=block.timestamp,
                transactions_json=json.dumps(tx_list),
                previous_hash=block.previous_hash,
                hash=block.hash,
                nonce=0,
                validator=block.validator,
                signature=block.signature
            )
            current_idx += 1

    def GetState(self, request, context):
        """Get account state."""
        try:
            account = self.blockchain.storage.get_account(request.address)
            if account:
                return miner_pb2.GetStateResponse(
                    address=request.address,
                    balance=account.get("balance", 0.0),
                    nonce=0, # Nonce not fully tracked yet
                    exists=True,
                    data=json.dumps(account)
                )
            else:
                return miner_pb2.GetStateResponse(
                    address=request.address,
                    balance=0.0,
                    nonce=0,
                    exists=False
                )
        except Exception as e:
            print(f"Error getting state: {e}")
            return miner_pb2.GetStateResponse(exists=False)

    def Call(self, request, context):
        """Execute a read-only contract call."""
        try:
            args = json.loads(request.args_json)
            result = self.blockchain.execute_call_readonly(
                request.contract_address,
                request.method,
                args,
                sender=request.sender if request.sender else None
            )
            return miner_pb2.CallResponse(
                success=True,
                result_json=json.dumps(result),
                error=""
            )
        except Exception as e:
            print(f"Error executing call: {e}")
            return miner_pb2.CallResponse(
                success=False,
                result_json="",
                error=str(e)
            )

    def GetData(self, request, context):
        """Get data from storage."""
        try:
            val = self.blockchain.get_data(request.address, request.key)
            if val is not None:
                return miner_pb2.GetDataResponse(data=str(val), exists=True)
            else:
                return miner_pb2.GetDataResponse(exists=False)
        except Exception as e:
            print(f"Error getting data: {e}")
            return miner_pb2.GetDataResponse(exists=False)

    def GetBlock(self, request, context):
        """Get block by hash or index."""
        try:
            block = None
            if request.hash:
                # Find by hash using storage
                block = self.blockchain.storage.get_block(request.hash)
            else:
                # Find by index
                if request.index == -1:
                    block = self.blockchain.get_latest_block()
                else:
                    block = self.blockchain.storage.get_block(request.index)
            
            if not block:
                context.set_code(grpc.StatusCode.NOT_FOUND)
                context.set_details("Block not found")
                return miner_pb2.BlockResponse()

            # Serialize transactions
            tx_list = []
            for tx in block.transactions:
                if hasattr(tx, 'to_dict'):
                    tx_data = tx.to_dict()
                else:
                    tx_data = {
                        "principal_type": tx.principal_type,
                        "principal_id": tx.principal_id,
                        "app_id": tx.app_id,
                        "type": tx.type,
                        "payload": tx.payload,
                        "auth": tx.auth,
                        "hash": tx.calculate_hash() if hasattr(tx, 'calculate_hash') else tx.get('hash')
                    }
                tx_list.append(tx_data)
            
            return miner_pb2.BlockResponse(
                index=block.index,
                timestamp=block.timestamp,
                transactions_json=json.dumps(tx_list),
                previous_hash=block.previous_hash,
                hash=block.hash,
                nonce=0,
                validator=block.validator,
                signature=block.signature
            )
        except Exception as e:
            print(f"Error getting block: {e}")
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return miner_pb2.BlockResponse()

    def _json_serializer(self, obj):
        """Helper to serialize objects like Principal"""
        # Import dynamically or assume Principal available if imported
        from sol.bytecode import Principal
        if isinstance(obj, Principal):
            return obj.id
        raise TypeError(f"Object of type {obj.__class__.__name__} is not JSON serializable")

    def GetTransaction(self, request, context):
        """Get transaction by hash."""
        try:
            # Check receipts first for status and events
            receipt = self.blockchain.receipts.get(request.hash)
            events = []
            status = "PENDING"
            error = ""
            
            if receipt:
                status = receipt["status"]
                error = receipt.get("error", "")
                # Convert events to proto
                for e in receipt.get("events", []):
                    events.append(miner_pb2.EventResponse(
                        contract_address=e["contract"],
                        event_name=e["name"],
                        args_json=json.dumps(e["args"], default=self._json_serializer),
                        tx_hash=request.hash,
                        block_index=-1, # TODO: Store block index in receipt
                        timestamp=0 # TODO: Store timestamp
                    ))

                # Get contract address from receipt if available
                # contract_address = receipt.get("contract_address", "")
                
                # We can't return full response here because receipt doesn't have tx data.
                # Use it to augment stored_tx later if needed, but storage should have it.
                pass

            # Try to fetch from storage if not in receipts (or if receipts are empty after restart)
            stored_tx = self.blockchain.storage.get_transaction(request.hash)
            if stored_tx:
                # Convert events to proto
                events = []
                for e in stored_tx["events"]:
                    events.append(miner_pb2.EventResponse(
                        contract_address=e["contract"],
                        event_name=e["name"],
                        args_json=json.dumps(e["args"], default=self._json_serializer),
                        tx_hash=request.hash,
                        block_index=stored_tx["block_idx"],
                        timestamp=stored_tx["timestamp"]
                    ))

                return miner_pb2.TransactionResponse(
                    hash=stored_tx["hash"],
                    principal_type=stored_tx["data"]["principal_type"],
                    principal_id=stored_tx["data"]["principal_id"],
                    app_id=stored_tx["data"].get("app_id", ""),
                    type=stored_tx["data"]["type"],
                    payload_json=json.dumps(stored_tx["data"]["payload"], default=self._json_serializer),
                    timestamp=stored_tx["timestamp"],
                    status=stored_tx["status"],
                    block_index=stored_tx["block_idx"],
                    error=stored_tx["error"],
                    events=events,
                    contract_address=stored_tx.get("contract_address", "")
                )

            
            # Check mempool
            for tx in self.blockchain.pending_transactions:
                 if tx.calculate_hash() == request.hash:
                        return miner_pb2.TransactionResponse(
                            hash=request.hash,
                            principal_type=tx.principal_type,
                            principal_id=tx.principal_id,
                            app_id=tx.app_id if tx.app_id else "",
                            type=tx.type,
                            payload_json=json.dumps(tx.payload, default=self._json_serializer),
                            timestamp=tx.timestamp,
                            status="PENDING",
                            block_index=-1,
                            events=[]
                        )

            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details("Transaction not found")
            return miner_pb2.TransactionResponse()
        except Exception as e:
            print(f"Error getting tx: {e}")
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return miner_pb2.TransactionResponse()

    def SubscribeEvents(self, request, context):
        """Stream events."""
        # Simple polling implementation for now
        last_block_idx = self.blockchain.get_latest_block().index
        
        while not self.stop_event.is_set():
            latest = self.blockchain.get_latest_block()
            if latest.index > last_block_idx:
                # Process new blocks
                for idx in range(last_block_idx + 1, latest.index + 1):
                    block = self.blockchain.storage.get_block(idx)
                    if not block: continue
                    
                    # Check transactions in block
                    for tx in block.transactions:
                        tx_hash = tx.calculate_hash()
                        receipt = self.blockchain.receipts.get(tx_hash)
                        if receipt and receipt.get("events"):
                            for e in receipt["events"]:
                                # Filter by contract address if requested
                                if request.contract_address and e["contract"] != request.contract_address:
                                    continue
                                    
                                yield miner_pb2.EventResponse(
                                    contract_address=e["contract"],
                                    event_name=e["name"],
                                    args_json=json.dumps(e["args"], default=self._json_serializer),
                                    tx_hash=tx_hash,
                                    block_index=block.index,
                                    timestamp=block.timestamp
                                )
                
                last_block_idx = latest.index
            
            time.sleep(1)

    # --- Client Methods ---

    def broadcast_transaction(self, tx):
        """Broadcast a transaction to all peers."""
        for peer in self.peers:
            try:
                with grpc.insecure_channel(peer) as channel:
                    stub = miner_pb2_grpc.MinerServiceStub(channel)
                    req = miner_pb2.TransactionRequest(
                        principal_type=tx.principal_type,
                        principal_id=tx.principal_id,
                        app_id=tx.app_id if tx.app_id else "",
                        type=tx.type,
                        payload_json=json.dumps(tx.payload),
                        auth_json=json.dumps(tx.auth),
                        timestamp=tx.timestamp
                    )
                    stub.SubmitTransaction(req)
            except Exception as e:
                print(f"Failed to broadcast tx to {peer}: {e}")

    def broadcast_block(self, block):
        """Broadcast a mined block to all peers."""
        for peer in self.peers:
            try:
                with grpc.insecure_channel(peer) as channel:
                    stub = miner_pb2_grpc.MinerServiceStub(channel)
                    
                    # Serialize transactions
                    tx_list = []
                    for tx in block.transactions:
                        if hasattr(tx, 'to_dict'):
                            tx_data = tx.to_dict()
                        else:
                            tx_data = {
                                "principal_type": tx.principal_type,
                                "principal_id": tx.principal_id,
                                "app_id": tx.app_id,
                                "type": tx.type,
                                "payload": tx.payload,
                                "auth": tx.auth
                            }
                        tx_list.append(tx_data)
                        
                    req = miner_pb2.BlockRequest(
                        index=block.index,
                        timestamp=block.timestamp,
                        transactions_json=json.dumps(tx_list),
                        previous_hash=block.previous_hash,
                        hash=block.hash,
                        nonce=0,
                        validator=block.validator,
                        signature=block.signature
                    )
                    stub.ProposeBlock(req)
            except Exception as e:
                print(f"Failed to broadcast block to {peer}: {e}")

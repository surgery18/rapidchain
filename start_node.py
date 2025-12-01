import time
import sys
from chain.blockchain import Blockchain
from chain.node import Node

def main():
    # Redirect output to file
    sys.stdout = open("node.log", "w", buffering=1)
    sys.stderr = sys.stdout
    
    print("Initializing Blockchain...")
    # Use a separate DB for testing to avoid messing up main chain if any
    blockchain = Blockchain("test_blockchain.db")
    
    # Fund test wallet
    test_addr = "0xc0e1a9546e05f6a4814b8d1264f73dbdd82f0536"
    blockchain.storage.save_account(test_addr, {"balance": 1000, "nonce": 0})
    print(f"Funded {test_addr} with 1000 COINS")
    
    print("Starting Node on port 50051...")
    node = Node(blockchain, port=50051)
    node.start()

    # Mining Loop
    import threading
    def mine_loop():
        while True:
            time.sleep(5)
            if blockchain.pending_transactions:
                print(f"Mining block with {len(blockchain.pending_transactions)} transactions...")
                # Create and mine block
                # Simplified: just take all pending
                txs = blockchain.pending_transactions[:]
                blockchain.pending_transactions = [] # Clear mempool
                
                from chain.block import Block
                new_block = Block(0, txs, "0") # Index/PrevHash will be fixed by add_block
                
                # Mock Validator
                new_block.validator = "System"
                
                blockchain.add_block(new_block)
                print(f"Mined Block #{new_block.index}!")

    threading.Thread(target=mine_loop, daemon=True).start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Stopping node...")
        node.stop()

if __name__ == "__main__":
    main()

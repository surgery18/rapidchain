import unittest
import time
import os
import shutil
import threading


import sys

# Add the parent directory to the Python path to allow importing 'sol'
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from chain.blockchain import Blockchain
from chain.node import Node
from chain.miner import Miner
from chain.transaction import Transaction
from chain.wallet import Wallet

class TestDistributed(unittest.TestCase):
    def setUp(self):
        # Setup directories for separate nodes
        self.db_path_1 = "node1.db"
        self.db_path_2 = "node2.db"
        
        if os.path.exists(self.db_path_1): os.remove(self.db_path_1)
        if os.path.exists(self.db_path_2): os.remove(self.db_path_2)
        
        # Initialize Blockchains
        self.chain1 = Blockchain(self.db_path_1)
        self.chain2 = Blockchain(self.db_path_2)
        
        # Initialize Nodes
        self.node1 = Node(self.chain1, port=50051)
        self.node2 = Node(self.chain2, port=50052)
        
        # Start Nodes
        self.node1.start()
        self.node2.start()
        
        # Connect Peers
        self.node1.connect_to_peer("localhost:50052")
        self.node2.connect_to_peer("localhost:50051")
        
        # Fund the wallet in both chains (since they are separate DBs)
        self.wallet = Wallet()
        initial_state = {"balance": 1000, "code": None, "storage": {}, "owner_app": None}
        self.chain1.storage.save_account(self.wallet.address, initial_state)
        self.chain2.storage.save_account(self.wallet.address, initial_state)

        # Initialize Miner on Node 1 (Validator)
        self.miner = Miner(self.wallet, self.node1)

    def tearDown(self):
        self.node1.stop()
        self.node2.stop()
        if os.path.exists(self.db_path_1): os.remove(self.db_path_1)
        if os.path.exists(self.db_path_2): os.remove(self.db_path_2)

    def test_distributed_mining(self):
        print("\n--- Starting Distributed Mining Test ---")
        
        # 1. Create Transaction
        tx = Transaction("WALLET", self.wallet.address, None, "TRANSFER", {"amount": 100, "receiver": "0xBOB"}, {})
        tx.sign_wallet(self.wallet)
        
        # 2. Submit Transaction to Node 1 (via broadcast logic simulation or direct call)
        # In a real scenario, a client would call SubmitTransaction via gRPC.
        # Here we simulate the node receiving it or broadcasting it.
        # Let's use broadcast_transaction from Node 1 (it will send to Node 2)
        # But wait, Node 1 also needs to add it to its own pool if it originated there.
        # The current implementation of broadcast_transaction ONLY sends to peers.
        # So let's manually add to Node 1's pool and broadcast.
        self.chain1.pending_transactions.append(tx)
        self.node1.broadcast_transaction(tx)
        
        # Give some time for network propagation
        time.sleep(1)
        
        # 3. Verify Node 2 received the transaction
        # Note: In my Node implementation, SubmitTransaction adds to pending_transactions.
        # So Node 2 should have it.
        self.assertEqual(len(self.chain2.pending_transactions), 1)
        self.assertEqual(self.chain2.pending_transactions[0].calculate_hash(), tx.calculate_hash())
        print("Node 2 received transaction!")
        
        # 4. Mine Block on Node 1
        block = self.miner.mine_block()
        self.assertIsNotNone(block)
        
        # Give some time for block propagation
        time.sleep(1)
        
        # 5. Verify Node 2 accepted the block
        latest_2 = self.chain2.get_latest_block()
        self.assertEqual(latest_2.index, block.index)
        self.assertEqual(latest_2.hash, block.hash)
        print("Node 2 synced block!")

if __name__ == '__main__':
    unittest.main()

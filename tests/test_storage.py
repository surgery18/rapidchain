import unittest
import os
import shutil

import sys

# Add the parent directory to the Python path to allow importing 'sol'
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from chain.storage import Storage
from chain.block import Block
from chain.transaction import Transaction
from sol.bytecode import Principal

class TestStorage(unittest.TestCase):
    def setUp(self):
        self.db_path = "test_blockchain.db"
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        self.storage = Storage(self.db_path)

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_save_and_get_block(self):
        tx = Transaction("WALLET", "0xADDR", None, "TRANSFER", {"amount": 10}, {})
        block = Block(1, [tx], "0xPREV")
        block.hash = block.calculate_hash()
        
        self.storage.save_block(block)
        
        retrieved = self.storage.get_block(1)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.index, 1)
        self.assertEqual(retrieved.hash, block.hash)
        self.assertEqual(len(retrieved.transactions), 1)
        self.assertEqual(retrieved.transactions[0].payload["amount"], 10)

    def test_save_and_get_account(self):
        address = "0xUSER"
        state = {
            "balance": 100,
            "code": "PUSH 1",
            "storage": {"key": "value"},
            "owner_app": "app:test"
        }
        self.storage.save_account(address, state)
        
        retrieved = self.storage.get_account(address)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved["balance"], 100)
        self.assertEqual(retrieved["code"], "PUSH 1")
        self.assertEqual(retrieved["storage"]["key"], "value")
        self.assertEqual(retrieved["owner_app"], "app:test")

    def test_app_registry(self):
        app_id = "app:cool"
        pk = "0xPUBKEY"
        self.storage.save_app(app_id, pk)
        
        retrieved_pk = self.storage.get_app(app_id)
        self.assertEqual(retrieved_pk, pk)

if __name__ == '__main__':
    unittest.main()

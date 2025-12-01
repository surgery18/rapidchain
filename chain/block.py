import hashlib
import time
import json

class Block:
    def __init__(self, index, transactions, previous_hash, validator=None, signature=None):
        self.index = index
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.timestamp = time.time()
        self.validator = validator
        self.signature = signature
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        # Convert transactions to list of dicts if they are objects
        tx_data = [tx.to_dict() if hasattr(tx, 'to_dict') else tx for tx in self.transactions]
        
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "transactions": tx_data,
            "previous_hash": self.previous_hash,
            "validator": self.validator
        }, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

    def __repr__(self):
        return f"Block(index={self.index}, validator={self.validator}, hash={self.hash[:10]}...)"

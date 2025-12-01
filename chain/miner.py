from .block import Block

import hashlib
import time

class Miner:
    def __init__(self, wallet, node):
        self.wallet = wallet
        self.address = wallet.address
        self.node = node
        self.blockchain = node.blockchain

    def mine_block(self):
        """
        Mines (Validates) a block with all pending transactions.
        """
        transactions = self.blockchain.pending_transactions
        
        if not transactions:
            return None

        latest_block = self.blockchain.get_latest_block()
        new_block = Block(
            index=latest_block.index + 1,
            transactions=transactions,
            previous_hash=latest_block.hash,
            validator=self.address
        )
        
        # Proof of Stake: Sign the block
        print(f"Validator {self.address} signing block #{new_block.index}...")
        new_block.hash = new_block.calculate_hash()
        new_block.signature = self.wallet.sign(new_block.hash)
        
        print(f"Validator {self.address} signed block #{new_block.index}. Hash: {new_block.hash}")
        
        # Add to local chain and broadcast
        # Note: We should verify our own block logic too, but assuming it's valid for now
        self.blockchain.storage.save_block(new_block)
        self.blockchain.execute_block(new_block)
        self.blockchain.pending_transactions = []
        
        self.node.broadcast_block(new_block)
        
        return new_block

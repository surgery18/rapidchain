import sys
import os

# Add the parent directory to the Python path to allow importing 'sol'
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from chain.blockchain import Blockchain
from chain.miner import Miner
from chain.transaction import Transaction
from chain.wallet import Wallet

def test_blockchain():
    print("Initializing Blockchain...")
    my_chain = Blockchain()
    
    miner1 = Miner("Miner1")
    miner2 = Miner("Miner2")

    # Create wallets
    alice = Wallet()
    bob = Wallet()
    charlie = Wallet()
    dave = Wallet()
    eve = Wallet()

    # Create some transactions
    print("\nCreating transactions...")
    tx1 = Transaction("WALLET", alice.address, None, "TRANSFER", {"receiver": bob.address, "amount": 50})
    tx1.sign_wallet(alice)
    tx1.auth["public_key"] = alice.public_key_hex

    tx2 = Transaction("WALLET", bob.address, None, "DATA", {"message": "Call to vote"})
    tx2.sign_wallet(bob)
    tx2.auth["public_key"] = bob.public_key_hex

    tx3 = Transaction("WALLET", charlie.address, None, "DATA", {"message": "Hello Blockchain"})
    tx3.sign_wallet(charlie)
    tx3.auth["public_key"] = charlie.public_key_hex
    
    my_chain.add_transaction(tx1)
    my_chain.add_transaction(tx2)
    my_chain.add_transaction(tx3)

    print(f"Pending transactions: {len(my_chain.get_pending_transactions())}")

    print("\nMining block 1...")
    miner1.mine_block(my_chain)

    # More transactions
    tx4 = Transaction("WALLET", dave.address, None, "TRANSFER", {"receiver": eve.address, "amount": 100})
    tx4.sign_wallet(dave)
    tx4.auth["public_key"] = dave.public_key_hex
    my_chain.add_transaction(tx4)

    # Deploy a contract
    print("\nDeploying a contract...")
    contract_code = "class MyContract { ... }"
    tx5 = Transaction("WALLET", alice.address, None, "DEPLOY", {"code": contract_code})
    tx5.sign_wallet(alice)
    tx5.auth["public_key"] = alice.public_key_hex
    my_chain.add_transaction(tx5)

    print("\nMining block 2...")
    miner2.mine_block(my_chain)

    print("\nBlockchain content:")
    for block in my_chain.chain:
        print(block)
        if hasattr(block, 'transactions'):
            for tx in block.transactions:
                print(f"  - {tx}")

    print("\nVerifying chain validity...")
    if my_chain.is_chain_valid():
        print("Chain is VALID")
    else:
        print("Chain is INVALID")

    # Tamper with the chain
    print("\nTampering with block 1...")
    # Modify a transaction in block 1
    if len(my_chain.chain) > 1 and len(my_chain.chain[1].transactions) > 0:
        my_chain.chain[1].transactions[0].payload['amount'] = 1000000
        
        print("Verifying chain validity after tampering...")
        if my_chain.is_chain_valid():
            print("Chain is VALID")
        else:
            print("Chain is INVALID (Expected)")
    else:
        print("Skipping tamper test (no transactions in block 1)")

if __name__ == "__main__":
    test_blockchain()

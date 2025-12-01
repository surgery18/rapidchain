import sys
import os

# Add the parent directory to the Python path to allow importing 'sol'
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from chain.wallet import Wallet
from chain.transaction import Transaction
from chain.blockchain import Blockchain

def test_wallet():
    print("Initializing Blockchain...")
    my_chain = Blockchain()

    # Create wallets
    print("\nCreating wallets...")
    alice_wallet = Wallet()
    bob_wallet = Wallet()
    
    print(f"Alice's Address: {alice_wallet.address}")
    print(f"Bob's Address: {bob_wallet.address}")
    
    print(f"Alice's Mnemonic: {alice_wallet.mnemonic}")

    # Restore wallet test
    print("\nRestoring Alice's wallet from mnemonic...")
    restored_wallet = Wallet(alice_wallet.mnemonic)
    if restored_wallet.address == alice_wallet.address:
        print("Wallet restoration SUCCESSFUL")
    else:
        print("Wallet restoration FAILED")

    # Create and sign transaction
    print("\nCreating signed transaction (Alice -> Bob)...")
    tx1 = Transaction("WALLET", alice_wallet.address, None, "TRANSFER", {"receiver": bob_wallet.address, "amount": 50})
    tx1.sign_wallet(alice_wallet)
    # Add public key to auth for verification
    tx1.auth["public_key"] = alice_wallet.public_key_hex
    
    # Verify signature
    from chain.wallet import Wallet as WalletClass
    tx_hash = tx1.calculate_hash()
    if WalletClass.verify_signature(tx1.auth["public_key"], tx1.auth["wallet_signature"], tx_hash):
        print("Transaction signature VALID")
    else:
        print("Transaction signature INVALID")

    # Add to blockchain
    print("Adding transaction to blockchain...")
    tx2 = Transaction("WALLET", alice_wallet.address, None, "TRANSFER", {"receiver": bob_wallet.address, "amount": 10})
    if my_chain.add_transaction(tx2):
        print("Unsigned transaction added (FAIL)")
    else:
        print("Unsigned transaction rejected (SUCCESS)")

if __name__ == "__main__":
    test_wallet()

"""
Test Script for Admin Funding Feature
Generates System account credentials and tests admin funding
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from chain.wallet import Wallet
from wallet_client import WalletClient
import time

def generate_system_credentials():
    """Generate a new wallet for System account"""
    print("=" * 60)
    print("GENERATING SYSTEM ACCOUNT CREDENTIALS")
    print("=" * 60)
    
    # Create a new wallet for System account
    system_wallet = Wallet()
    
    print(f"\nSystem Account Address: System")
    print(f"Wallet Address (for signing): {system_wallet.address}")
    print(f"\n⚠️  IMPORTANT: Save this mnemonic securely!")
    print(f"This is your admin access key.\n")
    print(f"System Mnemonic:")
    print(f"{system_wallet.mnemonic}\n")
    print("=" * 60)
    
    return system_wallet.mnemonic

def test_admin_funding(admin_mnemonic, target_address, amount):
    """Test admin funding functionality"""
    print("\n" + "=" * 60)
    print("TESTING ADMIN FUNDING")
    print("=" * 60)
    
    client = WalletClient()
    
    # Load admin wallet
    print("\n1. Loading admin wallet...")
    admin_wallet = client.load_admin_wallet(admin_mnemonic)
    print(f"   ✓ Admin wallet loaded: {admin_wallet.address}")
    
    # Check System balance
    print("\n2. Checking System account balance...")
    system_balance = client.get_system_balance()
    print(f"   ✓ System balance: {system_balance:,.2f} COIN")
    
    if system_balance < amount:
        print(f"   ✗ Insufficient balance for funding {amount} COIN")
        return False
    
    # Fund target wallet
    print(f"\n3. Funding {amount} COIN to {target_address}...")
    result = client.admin_fund_wallet(admin_wallet, target_address, amount)
    
    if result["success"]:
        print(f"   ✓ Transaction successful!")
        print(f"   TX Hash: {result['tx_hash']}")
        
        # Wait for block to be mined
        print("\n4. Waiting for transaction to be mined...")
        time.sleep(3)
        
        # Check updated balance
        print("\n5. Verifying balances...")
        new_system_balance = client.get_system_balance()
        print(f"   System balance: {new_system_balance:,.2f} COIN (was {system_balance:,.2f})")
        
        target_account = client.get_account(target_address)
        if target_account and target_account.exists:
            print(f"   Target balance: {target_account.balance:,.2f} COIN")
        else:
            print(f"   Target account not yet created (transaction pending)")
        
        print("\n✓ Admin funding test PASSED!")
        return True
    else:
        print(f"   ✗ Transaction failed: {result['message']}")
        return False

if __name__ == "__main__":
    print("\n🚀 RapidChain Admin Funding System\n")
    
    # Generate System credentials (only need to do this once)
    print("To generate new System account credentials, uncomment the line below:")
    print("# admin_mnemonic = generate_system_credentials()")
    
    # Example: Test admin funding
    print("\n" + "=" * 60)
    print("USAGE INSTRUCTIONS")
    print("=" * 60)
    print("""
1. Generate System account mnemonic (first time only)
2. Use the Admin panel in the GUI to unlock with the mnemonic
3. Fund any wallet address from the GUI
    
Or use this script to test programmatically:

    admin_mnemonic = "your twelve word mnemonic here"
    target_address = "0x1234..."  # Address to fund
    amount = 1000.0  # Amount in COIN
    
    test_admin_funding(admin_mnemonic, target_address, amount)
""")
    
    print("\n⚠️  Security Note:")
    print("Keep the System account mnemonic secure!")
    print("Anyone with this mnemonic can fund any wallet.")
    print("=" * 60 + "\n")

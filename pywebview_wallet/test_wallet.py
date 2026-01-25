
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from wallet_client import WalletClient

try:
    print("Initializing WalletClient...")
    client = WalletClient()
    print("Loading wallet...")
    success = client.load_wallet()
    print(f"Load wallet result: {success}")
    if success:
        print(f"Address: {client.wallet.address}")
    else:
        print("Failed to load wallet (File not found?)")
except Exception as e:
    print(f"CRASH: {e}")
    import traceback
    traceback.print_exc()

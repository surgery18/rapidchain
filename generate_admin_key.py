"""
Simple script to generate System account mnemonic
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from chain.wallet import Wallet

print("=" * 70)
print(" " * 15 + "SYSTEM ACCOUNT CREDENTIALS")
print("=" * 70)

wallet = Wallet()

print(f"\n📝 System Account Mnemonic (SAVE THIS SECURELY):\n")
print(f"   {wallet.mnemonic}\n")
print(f"📍 Wallet Address: {wallet.address}")
print(f"🔑 Public Key: {wallet.public_key_hex[:32]}...\n")

print("=" * 70)
print("\n⚠️  IMPORTANT SECURITY NOTES:")
print("   • This mnemonic grants admin access to fund any wallet")
print("   • Keep it secure and never share it")
print("   • Use it in the Admin panel to unlock admin features")
print("   • The System account starts with 1,000,000,000 COIN")
print("=" * 70)
print("\n✅ You can now use this mnemonic in the GUI Admin panel!\n")

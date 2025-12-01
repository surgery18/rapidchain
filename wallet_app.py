#!/usr/bin/env python3
"""
RapidChain Wallet CLI
Command-line interface for wallet operations
"""
import argparse
import json
from wallet_client import WalletClient

def main():
    parser = argparse.ArgumentParser(description="RapidChain Wallet CLI")
    subparsers = parser.add_subparsers(dest="command", help="Command to run")
    
    # Create
    subparsers.add_parser("create", help="Create a new wallet")
    
    # Restore
    restore_parser = subparsers.add_parser("restore", help="Restore wallet from mnemonic")
    
    # Info
    subparsers.add_parser("info", help="Show wallet info and balance")
    
    # Transfer
    transfer_parser = subparsers.add_parser("transfer", help="Send coins")
    transfer_parser.add_argument("receiver", help="Receiver address")
    transfer_parser.add_argument("amount", type=float, help="Amount to send")
    
    # Call (Read-only)
    call_parser = subparsers.add_parser("call", help="Call a smart contract (read-only)")
    call_parser.add_argument("--contract", required=True, help="Contract address")
    call_parser.add_argument("--method", required=True, help="Method name")
    call_parser.add_argument("--args", default="[]", help="Arguments as JSON list")
    call_parser.add_argument("--sender", help="Simulate call from this address")
    
    # Exec (State-changing)
    exec_parser = subparsers.add_parser("exec", help="Execute a smart contract transaction")
    exec_parser.add_argument("--contract", required=True, help="Contract address")
    exec_parser.add_argument("--method", required=True, help="Method name")
    exec_parser.add_argument("--args", default="[]", help="Arguments as JSON list")
    
    # Deploy
    deploy_parser = subparsers.add_parser("deploy", help="Deploy a smart contract")
    deploy_parser.add_argument("--code", required=True, help="Contract source file")
    deploy_parser.add_argument("--as-app", help="Deploy as App (provide App ID)")
    
    args = parser.parse_args()
    
    client = WalletClient()
    
    try:
        if args.command == "create":
            result = client.create_wallet()
            print(f"✓ Wallet created!")
            print(f"\n⚠️  SAVE YOUR MNEMONIC PHRASE:")
            print(f"{result['mnemonic']}\n")
            print(f"Address: {result['address']}")
            
        elif args.command == "restore":
            print("Enter your mnemonic phrase:")
            mnemonic = input().strip()
            result = client.restore_wallet(mnemonic)
            print(f"✓ Wallet restored!")
            print(f"Address: {result['address']}")
            
        elif args.command == "info":
            if not client.load_wallet():
                print("✗ No wallet found. Create one first.")
                return
            info = client.get_info()
            print(f"Address: {info['address']}")
            print(f"Balance: {info['balance']} COIN")
            print(f"Nonce: {info['nonce']}")
            
        elif args.command == "transfer":
            if not client.load_wallet():
                print("✗ No wallet found. Create one first.")
                return
            result = client.transfer(args.receiver, args.amount)
            if result["success"]:
                print(f"✓ Transaction submitted!")
                print(f"Hash: {result['tx_hash']}")
            else:
                print(f"✗ Transaction failed: {result['message']}")
                
        elif args.command == "call":
            if not client.load_wallet():
                print("✗ No wallet found. Create one first.")
                return
            try:
                call_args = json.loads(args.args)
            except json.JSONDecodeError:
                print("✗ Invalid JSON for args")
                return
            
            result = client.call_contract(args.contract, args.method, call_args, args.sender)
            print(f"Result: {result}")
            
        elif args.command == "exec":
            if not client.load_wallet():
                print("✗ No wallet found. Create one first.")
                return
            try:
                call_args = json.loads(args.args)
            except json.JSONDecodeError:
                print("✗ Invalid JSON for args")
                return
            
            result = client.exec_contract(args.contract, args.method, call_args)
            if result["success"]:
                print(f"✓ Transaction submitted!")
                print(f"Hash: {result['tx_hash']}")
            else:
                print(f"✗ Transaction failed: {result['message']}")
                
        elif args.command == "deploy":
            if not client.load_wallet():
                print("✗ No wallet found. Create one first.")
                return
            
            # Read contract code
            try:
                with open(args.code, "r") as f:
                    code = f.read()
            except FileNotFoundError:
                print(f"✗ File not found: {args.code}")
                return
            
            result = client.deploy_contract(code, as_app=args.as_app)
            if result["success"]:
                print(f"✓ Contract deployed!")
                print(f"Tx Hash: {result['tx_hash']}")
                print(f"\nCheck node logs for contract address.")
            else:
                print(f"✗ Deployment failed: {result['message']}")
        else:
            parser.print_help()
            
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

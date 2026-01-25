"""
Demo Setup Script - Deploys the demo contract and updates server.py
Run this after starting the node to set up the demo.
"""
import sys
import os
import time
import re

# Add parent directory for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from chain.wallet import Wallet
from chain.transaction import Transaction
from wallet_client import WalletClient

# App configuration
APP_ID = "demo-app"
APP_MNEMONIC = "endless cream use permit drama edit nurse gorilla usage choose enable employ"

# Demo contract code (using correct RapidChain syntax)
CONTRACT_CODE = '''
// Demo contract showing app, user, and wallet principal access controls
contract DemoPrincipals {
    // Storage
    public Integer appActionCount = 0;
    public Integer userActionCount = 0;
    public Integer walletActionCount = 0;
    public Map<address, Integer> balances;

    // Events
    event AppAction(address caller);
    event UserAction(address caller);
    event WalletAction(address caller);

    // Only callable by the APP that deployed this contract
    function appMint(address target, Integer amount) app {
        this.balances[target] += amount;
        this.appActionCount += 1;
        emit AppAction(msg.sender);
    }

    // Only callable by USERs (virtual identities managed by an app)
    function userClaim() user {
        this.balances[msg.sender] += 10;
        this.userActionCount += 1;
        emit UserAction(msg.sender);
    }

    // Only callable by WALLET holders (traditional crypto wallets)
    function walletTransfer(address to, Integer amount) wallet {
        require(this.balances[msg.sender] >= amount, "Insufficient balance");
        this.balances[msg.sender] -= amount;
        this.balances[to] += amount;
        this.walletActionCount += 1;
        emit WalletAction(msg.sender);
    }

    // Anyone can check balances (view function)
    function balanceOf(address owner) public view returns (Integer) {
        return this.balances[owner];
    }

    // View individual action counts
    function getAppActionCount() public view returns (Integer) {
        return this.appActionCount;
    }

    function getUserActionCount() public view returns (Integer) {
        return this.userActionCount;
    }

    function getWalletActionCount() public view returns (Integer) {
        return this.walletActionCount;
    }
}
'''

def main():
    print("=" * 50)
    print("  RapidChain Demo Setup")
    print("=" * 50)
    
    # Initialize
    client = WalletClient()
    app_wallet = Wallet(APP_MNEMONIC)
    client.wallet = app_wallet
    
    print(f"\n✓ App Wallet: {app_wallet.address}")
    print(f"✓ App ID: {APP_ID}")
    
    # Check node connection
    try:
        block = client.get_latest_block()
        print(f"✓ Node connected (Block #{block.index if block else 0})")
    except Exception as e:
        print(f"\n✗ Cannot connect to node. Is start_node.py running?")
        print(f"  Error: {e}")
        return
    
    # Compile contract to bytecode
    print(f"\n📦 Compiling demo contract...")
    
    from sol.lexer import Lexer
    from sol.lang_ast import Parser
    from sol.compiler import Compiler
    from sol.bytecode import to_hex
    
    try:
        lexer = Lexer(CONTRACT_CODE)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        ast = parser.parse()
        compiler = Compiler(ast)
        bytecode = compiler.compile()
        bytecode_hex = to_hex(bytecode)
        print(f"✓ Contract compiled ({len(bytecode_hex)} bytes)")
    except Exception as e:
        print(f"✗ Compilation failed: {e}")
        return
    
    # Deploy contract
    print(f"\n� Deploying demo contract...")
    
    tx = Transaction("APP", app_wallet.address, APP_ID, "DEPLOY", {
        "code": bytecode_hex,
        "name": "DemoPrincipals"
    })
    tx.sign_app(app_wallet)
    
    result = client.submit_transaction(tx)
    if not result.get("success"):
        print(f"✗ Failed to submit: {result.get('message')}")
        return
    
    tx_hash = result.get("tx_hash")
    print(f"✓ Transaction submitted: {tx_hash}")
    
    contract_address = None
    
    # Wait for mining
    print(f"\n⏳ Waiting for transaction to be mined...")
    for i in range(30):  # Wait up to 30 seconds
        time.sleep(1)
        try:
            tx_info = client.get_transaction(tx_hash)
            if tx_info and tx_info.status and tx_info.status != "PENDING":
                if tx_info.status == "SUCCESS":
                    print(f"✓ Transaction mined in block #{tx_info.block_index}!")
                    # Get contract address from transaction info
                    # Note: wallet_client returns a dict-like object (protobuf wrapper or dict)
                    # We should check both attribute and key access just in case
                    contract_address = getattr(tx_info, "contract_address", None)
                    if not contract_address and hasattr(tx_info, "get"):
                         contract_address = tx_info.get("contract_address")
                    
                    if not contract_address:
                         print("⚠ Contract address not found in transaction response!")
                         return
                    
                    print(f"✓ Deployed Contract Address: {contract_address}")
                    break
                else:
                    print(f"✗ Transaction failed: {tx_info.error}")
                    return
        except Exception as e:
            # print(f"Error checking tx: {e}")
            pass
        
        if i % 5 == 4:
            print(f"  Still waiting... ({i+1}s)")
    else:
        print(f"⚠ Transaction still pending after 30s. It may be mined later.")
        return
    
    # Update server.py
    server_path = os.path.join(os.path.dirname(__file__), "server.py")
    print(f"\n📝 Updating server.py with new contract address...")
    
    with open(server_path, "r") as f:
        content = f.read()
    
    # Replace contract address
    content = re.sub(
        r'CONTRACT_ADDRESS = "[^"]*"',
        f'CONTRACT_ADDRESS = "{contract_address}"',
        content
    )
    
    with open(server_path, "w") as f:
        f.write(content)
    
    print(f"✓ Updated CONTRACT_ADDRESS in server.py")
    
    print(f"\n" + "=" * 50)
    print(f"  ✅ Demo Setup Complete!")
    print(f"=" * 50)
    print(f"\nContract Address: {contract_address}")
    print(f"\nNext steps:")
    print(f"  1. Restart the demo server: py server.py")
    print(f"  2. Open http://localhost:5000")
    print(f"  3. Connect your wallet and try the actions!")

if __name__ == "__main__":
    main()

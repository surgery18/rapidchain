import sys
import os

# Add the parent directory to the Python path to allow importing 'sol'
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import time
from chain.blockchain import Blockchain
from chain.transaction import Transaction
from chain.wallet import Wallet
from chain.miner import Miner
from sol.compiler import Compiler
from sol.lexer import Lexer
from sol.lang_ast import Parser
from sol.bytecode import to_hex

def compile_source(code):
    tokens = Lexer(code).tokenize()
    ast = Parser(tokens).parse()
    compiler = Compiler(ast)
    bytecode = compiler.compile()
    return bytecode

def test_principals():
    print("Initializing Blockchain...")
    chain = Blockchain()
    miner = Miner("Miner1")

    # 1. Setup Identities
    # App Identity
    app_wallet = Wallet()
    app_id = "app:my-awesome-app"
    print(f"App ID: {app_id}")
    print(f"App Public Key: {app_wallet.public_key_hex}")
    
    # Register App
    chain.register_app(app_id, app_wallet.public_key_hex)

    # User Identity (Virtual)
    user_id = "user:alice"
    print(f"User ID: {user_id}")

    # Wallet Identity (Traditional)
    wallet_user = Wallet()
    print(f"Wallet Address: {wallet_user.address}")

    # Fund the Wallet (System transfer)
    # We need to bypass signature check for system funding or use a pre-funded genesis wallet.
    # For this test, let's just hack the state directly for the wallet user
    chain.state[wallet_user.address] = {"balance": 1000, "code": None, "storage": {}}
    
    # Also fund the App Principal?
    # App Principal Hash:
    app_principal_hash = chain.get_principal_hash("APP", app_id, None)
    chain.state[app_principal_hash] = {"balance": 1000, "code": None, "storage": {}}
    
    # Fund User Principal?
    user_principal_hash = chain.get_principal_hash("USER", user_id, app_id)
    chain.state[user_principal_hash] = {"balance": 1000, "code": None, "storage": {}}

    print(f"App Principal Hash: {app_principal_hash}")
    print(f"User Principal Hash: {user_principal_hash}")

    # 2. Deploy Contract with Access Controls
    contract_source = """
    contract AccessControlTest {
        public Integer app_calls = 0;
        public Integer user_calls = 0;
        public Integer wallet_calls = 0;

        function appOnly() app {
            app_calls = app_calls + 1;
        }

        function userOnly() user {
            user_calls = user_calls + 1;
        }

        function walletOnly() wallet {
            wallet_calls = wallet_calls + 1;
        }
        
        function checkMsg() public {
            // print("Msg Sender Kind:");
            // print(msg.type);
            // print("Msg App:");
            // print(msg.app);
        }
    }
    """
    
    print("\nDeploying Contract...")
    bytecode = compile_source(contract_source)
    hex_bytecode = to_hex(bytecode)
    
    # Deploy using App Principal
    tx_deploy = Transaction("APP", app_id, app_id, "DEPLOY", {"code": hex_bytecode})
    tx_deploy.sign_app(app_wallet)
    chain.add_transaction(tx_deploy)
    
    miner.mine_block(chain)
    
    # Find contract address
    contract_addr = None
    for addr, account in chain.state.items():
        if account["code"] == hex_bytecode:
            contract_addr = addr
            break
    print(f"Contract deployed at: {contract_addr}")

    # 3. Test APP Transaction
    print("\n[Test] APP calling appOnly()...")
    tx_app = Transaction("APP", app_id, app_id, "CALL", {
        "contract": contract_addr,
        "method": "appOnly",
        "args": []
    })
    tx_app.sign_app(app_wallet)
    chain.add_transaction(tx_app)
    miner.mine_block(chain)

    # 4. Test USER Transaction
    print("\n[Test] USER calling userOnly()...")
    tx_user = Transaction("USER", user_id, app_id, "CALL", {
        "contract": contract_addr,
        "method": "userOnly",
        "args": []
    })
    tx_user.sign_app(app_wallet) # Signed by App!
    chain.add_transaction(tx_user)
    miner.mine_block(chain)

    # 5. Test WALLET Transaction
    print("\n[Test] WALLET calling walletOnly()...")
    tx_wallet = Transaction("WALLET", wallet_user.address, None, "CALL", {
        "contract": contract_addr,
        "method": "walletOnly",
        "args": []
    })
    tx_wallet.sign_wallet(wallet_user)
    # Need to attach public key for verification since it's not in registry
    tx_wallet.auth["public_key"] = wallet_user.public_key_hex 
    chain.add_transaction(tx_wallet)
    miner.mine_block(chain)

    # 6. Test Failures (Cross-Access)
    print("\n[Test] USER calling appOnly() (Should Fail)...")
    tx_fail = Transaction("USER", user_id, app_id, "CALL", {
        "contract": contract_addr,
        "method": "appOnly",
        "args": []
    })
    tx_fail.sign_app(app_wallet)
    chain.add_transaction(tx_fail)
    miner.mine_block(chain) # Should print execution failure or revert

    # 7. Verify State
    storage = chain.state[contract_addr]["storage"]
    print(f"\nFinal Storage: {storage}")
    
    if str(storage.get("app_calls")) == "1" and \
       str(storage.get("user_calls")) == "1" and \
       str(storage.get("wallet_calls")) == "1":
        print("SUCCESS: All access controls worked as expected.")
    else:
        print("FAILURE: State mismatch.")

if __name__ == "__main__":
    test_principals()

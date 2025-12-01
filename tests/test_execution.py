import sys
import os

# Add parent directory to path to allow imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from chain.blockchain import Blockchain
from chain.wallet import Wallet
from chain.transaction import Transaction
from chain.miner import Miner
from sol.compiler import Compiler
from sol.lexer import Lexer
from sol.lang_ast import Parser

def compile_source(code):
    tokens = Lexer(code).tokenize()
    ast = Parser(tokens).parse()
    bytecode = Compiler(ast).compile()
    return bytecode

def test_execution():
    print("Initializing Blockchain...")
    chain = Blockchain()
    miner = Miner("Miner1")

    # Create wallets
    alice = Wallet()
    bob = Wallet()
    
    print(f"Alice: {alice.address}")
    print(f"Bob: {bob.address}")

    # 1. Fund Alice (System transfer)
    # We cheat and set state directly for initial funding or use a genesis tx
    print("\nFunding Alice...")
    chain.state[alice.address] = {"balance": 1000, "code": None, "storage": {}}
    
    # 2. Transfer Alice -> Bob
    print("\n[TX] Alice -> Bob (50)")
    tx1 = Transaction("WALLET", alice.address, None, "TRANSFER", {"receiver": bob.address, "amount": 50})
    tx1.sign_wallet(alice)
    tx1.auth["public_key"] = alice.public_key_hex
    chain.add_transaction(tx1)
    
    miner.mine_block(chain)
    
    print(f"Alice Balance: {chain.state[alice.address]['balance']}")
    print(f"Bob Balance: {chain.state[bob.address]['balance']}")
    
    if chain.state[bob.address]['balance'] == 50:
        print("Transfer SUCCESS")
    else:
        print("Transfer FAILED")

    # 3. Deploy Contract
    print("\n[TX] Alice Deploys Contract")
    # Simple contract source
    contract_source = """
    contract Counter {
        public Integer count;
        
        function initialize() {
            count = 0;
        }
        
        function increment() {
            count = count + 1;
        }
        
        function getCount() returns (Integer) {
            return count;
        }
    }
    """
    from sol.bytecode import to_hex
    bytecode = compile_source(contract_source)
    hex_bytecode = to_hex(bytecode)
    
    tx2 = Transaction("WALLET", alice.address, None, "DEPLOY", {"code": hex_bytecode})
    tx2.sign_wallet(alice)
    tx2.auth["public_key"] = alice.public_key_hex
    chain.add_transaction(tx2)
    
    block = miner.mine_block(chain)
    
    # Find the contract address (it was printed, but we need it here)
    # In a real system, we'd get it from the receipt or event.
    # For this test, we can iterate state to find the new contract
    contract_addr = None
    for addr, account in chain.state.items():
        if account["code"] == hex_bytecode:
            contract_addr = addr
            break
            
    print(f"Contract deployed at: {contract_addr}")
    
    # 4. Call Contract (Initialize)
    print("\n[TX] Bob Calls initialize()")
    tx3 = Transaction("WALLET", bob.address, None, "CALL", {"contract": contract_addr, "method": "initialize", "args": []})
    tx3.sign_wallet(bob)
    tx3.auth["public_key"] = bob.public_key_hex
    chain.add_transaction(tx3)
    miner.mine_block(chain)
    
    # 5. Call Contract (Increment)
    print("\n[TX] Bob Calls increment()")
    tx4 = Transaction("WALLET", bob.address, None, "CALL", {"contract": contract_addr, "method": "increment", "args": []})
    tx4.sign_wallet(bob)
    tx4.auth["public_key"] = bob.public_key_hex
    chain.add_transaction(tx4)
    miner.mine_block(chain)
    
    # Verify storage
    storage = chain.state[contract_addr]["storage"]
    print(f"Contract Storage: {storage}")
    
    if str(storage.get("count")) == "1":
        print("Contract Execution SUCCESS")
    else:
        print("Contract Execution FAILED")

if __name__ == "__main__":
    test_execution()

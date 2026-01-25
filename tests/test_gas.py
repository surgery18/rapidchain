import sys
import os
import unittest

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
    from sol.bytecode import to_hex
    return to_hex(bytecode)

class TestGas(unittest.TestCase):
    class MockNode:
        def __init__(self, chain):
            self.blockchain = chain
        def broadcast_block(self, block):
            pass

    def setUp(self):
        self.db_path = "test_gas.db"
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
            
        self.chain = Blockchain(self.db_path)
        self.node = self.MockNode(self.chain)
        self.miner_wallet = Wallet()
        self.miner = Miner(self.miner_wallet, self.node)
        self.alice = Wallet()
        
        # Fund Alice and Miner
        self.chain.state[self.alice.address] = {"balance": 1000000, "code": None, "storage": {}}
        self.chain.state[self.miner_wallet.address] = {"balance": 2000, "code": None, "storage": {}}

    def tearDown(self):
        if os.path.exists(self.db_path):
            try:
                os.remove(self.db_path)
            except:
                pass

    def test_gas_exhaustion(self):
        try:
            print("\n--- Testing Gas Exhaustion ---")
            # Deploy infinite loop contract
            code = """
            contract Infinite {
                public Integer count;
                function loop() {
                    count = 0;
                    while (1==1) {
                        count = count + 1;
                    }
                }
            }
            """
            bytecode = compile_source(code)
            
            # Deploy
            tx_deploy = Transaction("WALLET", self.alice.address, None, "DEPLOY", {"code": bytecode})
            tx_deploy.sign_wallet(self.alice)
            tx_deploy.auth["public_key"] = self.alice.public_key_hex
            self.chain.add_transaction(tx_deploy)
            self.miner.mine_block()
            
            # Find contract
            contract_addr = None
            for addr, acc in self.chain.state.items():
                if acc["code"] == bytecode:
                    contract_addr = addr
                    break
            
            self.assertIsNotNone(contract_addr, "Contract should representdeployed")
            
            # Call loop() with limited gas
            gas_limit = 5000 
            
            tx_call = Transaction("WALLET", self.alice.address, None, "CALL", 
                                  {"contract": contract_addr, "method": "loop", "args": []},
                                  gas_limit=gas_limit)
            tx_call.sign_wallet(self.alice)
            tx_call.auth["public_key"] = self.alice.public_key_hex
            
            self.chain.add_transaction(tx_call)
            self.miner.mine_block()
            
            # Check receipt
            tx_hash = tx_call.calculate_hash()
            receipt = self.chain.receipts.get(tx_hash)
            
            print(f"Receipt: {receipt}")
            
            self.assertEqual(receipt["status"], "FAILED")
            self.assertIn("Gas Limit Exceeded", receipt["error"])
        except Exception as e:
            import traceback
            traceback.print_exc()
            raise e

    def test_sufficient_gas(self):
        try:
            print("\n--- Testing Sufficient Gas ---")
            code = """
            contract Simple {
                public Integer count;
                function increment() {
                    count = 0;
                    count = count + 1;
                }
            }
            """
            bytecode = compile_source(code)
            
            # Deploy
            tx_deploy = Transaction("WALLET", self.alice.address, None, "DEPLOY", {"code": bytecode})
            tx_deploy.sign_wallet(self.alice)
            self.chain.add_transaction(tx_deploy)
            self.miner.mine_block()
            
            contract_addr = None
            for addr, acc in self.chain.state.items():
                if acc["code"] == bytecode:
                    contract_addr = addr
                    break
                    
            # Call with enough gas
            gas_limit = 10000 
            tx_call = Transaction("WALLET", self.alice.address, None, "CALL", 
                                  {"contract": contract_addr, "method": "increment", "args": []},
                                  gas_limit=gas_limit)
            tx_call.sign_wallet(self.alice)
            self.chain.add_transaction(tx_call)
            self.miner.mine_block()
            
            tx_hash = tx_call.calculate_hash()
            receipt = self.chain.receipts.get(tx_hash)
            
            print(f"Receipt: {receipt}")
            self.assertEqual(receipt["status"], "SUCCESS")
        except Exception as e:
            import traceback
            traceback.print_exc()
            raise e

if __name__ == '__main__':
    unittest.main()

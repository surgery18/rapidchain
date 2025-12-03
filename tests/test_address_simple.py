import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from sol.compiler import Compiler
from sol.lexer import Lexer
from sol.lang_ast import Parser
from sol.bytecode import VirtualMachine, to_hex, Principal

def compile_source(code):
    tokens = Lexer(code).tokenize()
    ast = Parser(tokens).parse()
    compiler = Compiler(ast)
    bytecode = compiler.compile()
    return bytecode

def simple_test():
    print("SIMPLE ADDRESS TYPE TEST")
    print("="*50)
    
    # Read the test contract
    with open('contracts/address_test.sol', 'r') as f:
        contract_source = f.read()
    
    print("\nStep 1: Compiling contract...")
    try:
        bytecode = compile_source(contract_source)
        print("SUCCESS: Compilation worked!")
    except Exception as e:
        print(f"FAILED: {e}")
        return
    
    print("\nStep 2: Creating VM...")
    vm = VirtualMachine(bytecode, address="0xCONTRACT123")
    wallet_principal = Principal("WALLET", "0xWALLET456")
    
    print("\nStep 3: Running constructor...")
    vm.run_contract_initialization()
    print("SUCCESS: Constructor executed")
    
    print("\nStep 4: Storing wallet address in map...")
    vm.call_function("testWalletAddress", [wallet_principal], wallet=wallet_principal)
    print("SUCCESS: testWalletAddress called")
    
    print("\nStep 5: Retrieving balance...")
    balance = vm.call_function("getBalance", [wallet_principal], wallet=wallet_principal)
    print(f"Balance value: {repr(balance)}")
    print(f"Balance type: {type(balance)}")
    
    if balance == 100:
        print("\n" + "="*50)
        print("SUCCESS! Address type is working correctly!")
        print("="*50)
    else:
        print(f"\nFAILED! Expected 100, got {balance}")

if __name__ == "__main__":
    simple_test()

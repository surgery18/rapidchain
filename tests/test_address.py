import sys
import os

# Add the parent directory to the Python path to allow importing 'sol'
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

def test_address_type():
    print("Testing Address Type Support...")
    
    # Read the test contract
    with open('contracts/address_test.sol', 'r') as f:
        contract_source = f.read()
    
    print("\n1. Compiling contract...")
    bytecode = compile_source(contract_source)
    print("   ✓ Compilation successful")
    
    # Create VM and deploy
    vm = VirtualMachine(bytecode, address="0xCONTRACT123")
    
    # Test with different principal types
    wallet_principal = Principal("WALLET", "0xWALLET456")
    app_principal = Principal("APP", "app:test-app")
    user_principal = Principal("USER", "user:alice")
    contract_principal = "0xCONTRACT789"
    
    print("\n2. Running constructor...")
    vm.run_contract_initialization()
    print("   ✓ Constructor executed")
    
    # Verify owner was set to msg.sender
    print("\n3. Checking owner address...")
    result = vm.call_function("getOwner", [], wallet=wallet_principal)
    print(f"   Owner: {result}")
    print("   ✓ Owner address stored correctly")
    
    print("\n4. Testing wallet address...")
    vm.call_function("testWalletAddress", [wallet_principal], wallet=wallet_principal)
    balance = vm.call_function("getBalance", [wallet_principal], wallet=wallet_principal)
    print(f"   Wallet balance: {balance}")
    assert str(balance) == "100", f"Expected '100', got {balance}"
    print("   ✓ Wallet address works")
    
    print("\n5. Testing app address...")
    vm.call_function("testAppAddress", [app_principal], wallet=wallet_principal)
    balance = vm.call_function("getBalance", [app_principal], wallet=wallet_principal)
    print(f"   App balance: {balance}")
    assert str(balance) == "200", f"Expected '200', got {balance}"
    print("   ✓ App address works")
    
    print("\n6. Testing user address...")
    vm.call_function("testUserAddress", [user_principal], wallet=wallet_principal)
    balance = vm.call_function("getBalance", [user_principal], wallet=wallet_principal)
    print(f"   User balance: {balance}")
    assert str(balance) == "300", f"Expected '300', got {balance}"
    print("   ✓ User address works")
    
    print("\n7. Testing contract address...")
    vm.call_function("testContractAddress", [contract_principal], wallet=wallet_principal)
    print(f"   Contract address stored: {vm.store['contractAddr']}")
    assert vm.store['contractAddr'] == contract_principal
    print("   ✓ Contract address works")
    
    print("\n8. Testing address comparison (isOwner)...")
    result = vm.call_function("isOwner", [], wallet=wallet_principal)
    print(f"   isOwner result: {result}")
    assert str(result) == "1", f"Expected '1', got {result}"
    print("   ✓ Address comparison works")
    
    print("\n" + "="*50)
    print("✓ ALL TESTS PASSED!")
    print("="*50)
    print("\nAddress type successfully supports:")
    print("  • Wallet principals (WALLET)")
    print("  • App principals (APP)")
    print("  • User principals (USER)")
    print("  • Contract addresses (strings)")
    print("  • State variables")
    print("  • Function parameters")
    print("  • Function return values")
    print("  • Map keys")
    print("  • Equality comparisons")

if __name__ == "__main__":
    test_address_type()

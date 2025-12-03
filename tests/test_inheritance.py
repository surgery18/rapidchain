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

def log(msg):
    with open("test_debug.log", "a") as f:
        f.write(str(msg) + "\n")
    print(msg)

def test_inheritance():
    if os.path.exists("test_debug.log"):
        os.remove("test_debug.log")
    log("Testing Inheritance Support...")
    
    # Read the test contract
    with open('contracts/inheritance_test.sol', 'r') as f:
        contract_source = f.read()
    
    log("\n1. Compiling contract...")
    try:
        bytecode = compile_source(contract_source)
        log("   [OK] Compilation successful")
        # Debug: Print bytecode to file
        with open("bytecode.log", "w") as f:
            for idx, op in enumerate(bytecode):
                f.write(f"{idx}: {op}\n")
        log("   [OK] Bytecode dumped to bytecode.log")
    except Exception as e:
        log(f"   [FAIL] Compilation failed: {e}")
        import traceback
        traceback.print_exc()
        return

    # Create VM and deploy
    vm = VirtualMachine(bytecode, address="0xCHILD_CONTRACT")
    
    log("\n2. Running initialization and constructor...")
    try:
        # Run global initialization (INIT_VARs)
        vm.run_contract_initialization()
        log("   [OK] Initialization executed")
        
        # Run constructor
        vm.call_function("__constructor__", [100, 200])
        log("   [OK] Constructor executed")
        log(f"   VM Store: {vm.store}")
    except Exception as e:
        log(f"   [FAIL] Constructor execution failed: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Verify state
    log("\n3. Verifying state variables...")
    # parentValue should be 100
    # childValue should be 200
    
    # getChildValue() -> 200
    res = vm.call_function("getChildValue", [])
    log(f"   getChildValue(): {res}")
    assert str(res) == "200", f"Expected 200, got {res}"
    
    # getParentValue() -> 100
    res = vm.call_function("getParentValue", [])
    log(f"   getParentValue(): {res}")
    assert str(res) == "100", f"Expected 100, got {res}"
    log("   [OK] State variables initialized correctly (Constructor chaining worked)")
    
    # Verify getTotal() -> 300 (super.getParentValue() + childValue)
    log("\n4. Verifying super method call (getTotal)...")
    res = vm.call_function("getTotal", [])
    log(f"   getTotal(): {res}")
    assert str(res) == "300", f"Expected 300, got {res}"
    log("   [OK] super.method() call worked")
    
    # Verify getName() -> "Child" (Overridden)
    log("\n5. Verifying method overriding (getName)...")
    res = vm.call_function("getName", [])
    log(f"   getName(): {res}")
    assert res == "Child", f"Expected 'Child', got {res}"
    log("   [OK] Method overriding worked")
    
    # Verify getParentNameViaSuper() -> "Parent"
    log("\n6. Verifying super.getName()...")
    res = vm.call_function("getParentNameViaSuper", [])
    log(f"   getParentNameViaSuper(): {res}")
    assert res == "Parent", f"Expected 'Parent', got {res}"
    log("   [OK] super.getName() worked")

    log("\n" + "="*50)
    log("[OK] ALL TESTS PASSED!")
    log("="*50)

if __name__ == "__main__":
    test_inheritance()

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from sol.compiler import Compiler
from sol.lexer import Lexer
from sol.lang_ast import Parser

def compile_code(code):
    try:
        tokens = Lexer(code).tokenize()
        ast = Parser(tokens).parse()
        compiler = Compiler(ast)
        compiler.compile()
        return True, None
    except Exception as e:
        return False, str(e)

def test_missing_override():
    print("Test 1: Missing 'override' modifier...")
    code = """
    contract Parent {
        function foo() public virtual {}
    }
    contract Child is Parent {
        function foo() public {} 
    }
    """
    success, error = compile_code(code)
    if not success and "missing 'override' modifier" in error:
        print("   [PASS] Correctly rejected missing override")
    else:
        print(f"   [FAIL] Expected error about missing override, got: {error}")

def test_missing_virtual():
    print("\nTest 2: Missing 'virtual' modifier on parent...")
    code = """
    contract Parent {
        function foo() public {}
    }
    contract Child is Parent {
        function foo() public override {}
    }
    """
    success, error = compile_code(code)
    if not success and "not marked 'virtual'" in error:
        print("   [PASS] Correctly rejected missing virtual")
    else:
        print(f"   [FAIL] Expected error about missing virtual, got: {error}")

def test_invalid_override():
    print("\nTest 3: 'override' on non-existent parent function...")
    code = """
    contract Parent {
    }
    contract Child is Parent {
        function foo() public override {}
    }
    """
    success, error = compile_code(code)
    if not success and "does not override any parent function" in error:
        print("   [PASS] Correctly rejected invalid override")
    else:
        print(f"   [FAIL] Expected error about invalid override, got: {error}")

if __name__ == "__main__":
    test_missing_override()
    test_missing_virtual()
    test_invalid_override()

import sys
import os

# Add parent directory to path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sol.lexer import Lexer
from sol.lang_ast import Parser
from sol.compiler import Compiler
from sol.bytecode import VirtualMachine

def test_arrays():
    source_code = """
    contract ArrayTest {
        public Integer[] arr;
        public Integer val;

        function test() public {
            arr = [1, 2, 3];
            arr[0] = 10;
            val = arr[1];
        }
    }
    """

    print("--- Source Code ---")
    print(source_code)

    # 1. Lexing
    lexer = Lexer(source_code)
    tokens = lexer.tokenize()
    # print("\n--- Tokens ---")
    # for token in tokens:
    #     print(token)

    # 2. Parsing
    parser = Parser(tokens)
    ast = parser.parse()
    # print("\n--- AST ---")
    # print(ast)

    # 3. Compiling
    compiler = Compiler(ast)
    bytecode = compiler.compile()
    # print("\n--- Bytecode ---")
    # from sol.compiler import format_as_asm
    # print(format_as_asm(bytecode))

    # 4. Execution
    vm = VirtualMachine(bytecode)
    vm.run_contract_initialization()
    
    print("\n--- Initial State ---")
    print(f"arr: {vm.store.get('arr')}")
    
    print("\n--- Running test() ---")
    vm.call_function("test", [])
    
    print("\n--- Final State ---")
    arr = vm.store.get('arr')
    val = vm.store.get('val')
    print(f"arr: {arr}")
    print(f"val: {val}")

    assert arr == [10, 2, 3]
    assert val == 2
    print("\nTEST PASSED")

if __name__ == "__main__":
    test_arrays()

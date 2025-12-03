import sys
import os

# Add parent directory to path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sol.lexer import Lexer
from sol.lang_ast import Parser
from sol.compiler import Compiler
from sol.bytecode import VirtualMachine

def test_arrays_loop():
    source_code = """
    contract ArrayLoopTest {
        public Integer[] numbers;
        public Integer sum;

        function test_loop() public {
            numbers = [10, 20, 30, 40, 50];
            sum = 0;
            
            for (Integer i = 0; i < numbers.length; i++) {
                sum += numbers[i];
            }
        }
    }
    """

    print("--- Source Code ---")
    print(source_code)

    # 1. Lexing
    lexer = Lexer(source_code)
    tokens = lexer.tokenize()

    # 2. Parsing
    parser = Parser(tokens)
    ast = parser.parse()

    # 3. Compiling
    compiler = Compiler(ast)
    bytecode = compiler.compile()

    # 4. Execution
    vm = VirtualMachine(bytecode)
    vm.run_contract_initialization()
    
    print("\n--- Initial State ---")
    print(f"numbers: {vm.store.get('numbers')}")
    print(f"sum: {vm.store.get('sum')}")
    
    print("\n--- Running test_loop() ---")
    vm.call_function("test_loop", [])
    
    print("\n--- Final State ---")
    numbers = vm.store.get('numbers')
    total_sum = vm.store.get('sum')
    print(f"numbers: {numbers}")
    print(f"sum: {total_sum}")

    assert numbers == [10, 20, 30, 40, 50]
    assert total_sum == 150
    print("\nTEST PASSED")

if __name__ == "__main__":
    test_arrays_loop()

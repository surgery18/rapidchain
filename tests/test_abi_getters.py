"""
Test script to verify that get_contract_abi correctly identifies automatic getters
"""
import sys
import os
import json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sol.compiler import Compiler
from sol.lang_ast import Parser
from sol.lexer import Lexer
from sol.bytecode import decode_numerical_bytecode, generate_numerical_bytecode, encode_hex_bytecode

# 1. Compile Contract
source = """
contract TestABI {
    public int myPublicVar = 123;
    public int[] myArray;
    
    function explicitFunction() public {
        return;
    }
}
"""

print("1. Compiling contract...")
lexer = Lexer(source)
tokens = lexer.tokenize()
parser = Parser(tokens)
ast = parser.parse()
compiler = Compiler(ast)
bytecode = compiler.compile()

# 2. Simulate get_contract_abi logic
print("\n2. Simulating get_contract_abi...")

# Convert to numerical and back to simulate what happens over the wire
numerical = generate_numerical_bytecode(bytecode)
instructions = decode_numerical_bytecode(numerical)

functions = []
current_func = None

for op in instructions:
    opcode = op[0]
    args = op[1:]
    
    if opcode == "FUNC_START":
        current_func = {
            "name": args[0],
            "params": [],
            "view": False,
            "payable": False
        }
        functions.append(current_func)
    elif opcode == "PARAM":
        # args: [name, type]
        if current_func:
            current_func["params"].append(f"{args[1]} {args[0]}")
    elif opcode == "SET_MUTABILITY":
        # args: [is_view]
        if current_func and args[0]:
            current_func["view"] = True
    elif opcode == "SET_PAYABLE":
        # args: [is_payable]
        if current_func and args[0]:
            current_func["payable"] = True
    elif opcode == "FUNC_END":
        current_func = None

# 3. Check results
print("\n3. Found Functions:")
found_getters = False
for f in functions:
    print(f" - {f['name']} (Params: {f['params']}, View: {f['view']})")
    if f['name'] == "myPublicVar":
        found_getters = True
    if f['name'] == "myArray":
        found_getters = True

if found_getters:
    print("\n✓ Getters found in ABI!")
else:
    print("\n✗ Getters NOT found in ABI!")
    sys.exit(1)

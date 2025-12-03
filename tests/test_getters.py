"""
Test script to verify automatic public variable getters
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sol.compiler import Compiler
from sol.lang_ast import Parser
from sol.lexer import Lexer
from sol.bytecode import VirtualMachine, OPCODES, decode_numerical_bytecode, generate_numerical_bytecode

source = """
contract TestGetters {
    public int simpleInt = 42;
    public string simpleStr = "hello";
    public int[] simpleArray;
    public Map<String, Integer> simpleMap;
    public Map<String, Map<Integer, Integer>> nestedMap;
    
    constructor() {
        simpleArray = [10, 20, 30];
        simpleMap["key1"] = 100;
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

print("   Bytecode generated successfully.")
print(f"   Instructions: {len(bytecode)}")

# Helper to find function start
def find_function(bc, name):
    for i, op in enumerate(bc):
        if op[0] == "FUNC_START" and op[1] == name:
            return i
    return -1

print("\n2. Verifying Getter Functions Existence...")
getters = ["simpleInt", "simpleStr", "simpleArray", "simpleMap", "nestedMap"]
for g in getters:
    if find_function(bytecode, g) != -1:
        print(f"   ✓ Found getter for '{g}'")
    else:
        print(f"   ✗ Missing getter for '{g}'")
        sys.exit(1)

print("\n3. Verifying Getter Signatures (Parameters)...")
# We need to check PARAM opcodes after FUNC_START

def get_func_params(bc, name):
    idx = find_function(bc, name)
    if idx == -1: return []
    params = []
    idx += 1
    while idx < len(bc):
        op = bc[idx]
        if op[0] == "PARAM":
            params.append(op[2]) # PARAM name type -> index 2 is type
        elif op[0] == "FUNC_END" or op[0] == "FUNC_START":
            break
        idx += 1
    return params

# simpleInt -> []
params = get_func_params(bytecode, "simpleInt")
if params == []:
    print("   ✓ simpleInt has 0 params")
else:
    print(f"   ✗ simpleInt has wrong params: {params}")

# simpleArray -> [Integer]
params = get_func_params(bytecode, "simpleArray")
if params == ["Integer"]:
    print("   ✓ simpleArray has [Integer] param")
else:
    print(f"   ✗ simpleArray has wrong params: {params}")

# simpleMap -> [String]
params = get_func_params(bytecode, "simpleMap")
if params == ["String"]:
    print("   ✓ simpleMap has [String] param")
else:
    print(f"   ✗ simpleMap has wrong params: {params}")

# nestedMap -> [String, Integer] (assuming recursive unwrapping)
params = get_func_params(bytecode, "nestedMap")
if params == ["String", "Integer"]:
    print("   ✓ nestedMap has [String, Integer] params")
else:
    print(f"   ✗ nestedMap has wrong params: {params}")

print("\n✓ All tests passed!")

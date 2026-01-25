# bytecode.py  ── fully‑implemented VM with safe STORE_INDEX and full opcode set
from typing import List, Tuple, Any, Dict
from collections import defaultdict

# ---------------------------------------------------------------------------
#                         1.  Opcode → integer map
# ---------------------------------------------------------------------------
OPCODES = {
    n: i
    for i, n in enumerate(
        [
            "CONTRACT_START",
            "CONTRACT_END",
            "INIT_VAR",
            "INIT_MAP",
            "INIT_NESTED_MAP",
            "INIT_ARRAY",
            "EVENT_DECLARE",
            "EVENT_PARAM",
            "EVENT_END",
            "FUNC_START",
            "PARAM",
            "SET_VISIBILITY",
            "SET_PAYABLE",
            "SET_MUTABILITY",
            "SET_PURE",
            "SET_WALLET",
            "SET_RETURN_TYPE",
            "FUNC_END",
            "LOAD",
            "STORE",
            "LOAD_INDEX",
            "STORE_INDEX",
            "LOAD_PROPERTY",
            "STORE_PROPERTY",
            "MAKE_ARRAY",
            "PUSH",
            "POP",
            "ADD",
            "SUB",
            "MUL",
            "DIV",
            "MOD",
            "EXP",
            "CALL",
            "EXT_CALL",
            "RETURN",
            "EMIT",
            "JUMP_IF_FALSE",
            "JUMP",
            "LOAD_MSG_SENDER",
            "LOAD_MSG_VALUE",
            "REQUIRE",
            "REQUIRE_WITH_MESSAGE",
            "REVERT",
            "REVERT_WITH_MESSAGE",
            "AND",
            "OR",
            "SET_REQUIRED_PRINCIPAL",
            "LOAD_MSG_APP",
            "LOAD_MSG_TYPE",
            "EQ",
            "NE",
            "LT",
            "GT",
            "LTE",
            "GTE",
        ],
        1,
    )
}

# Operand type tags for PUSH so we can round-trip ints / bools / strings
TYPE_STRING = 0
TYPE_INT = 1
TYPE_BOOL = 2
TYPE_NONE = 3
PUSH_TYPE_TAGS = {TYPE_STRING, TYPE_INT, TYPE_BOOL, TYPE_NONE}

# ---------------------------------------------------------------------------
#                         1.5. Gas Costs
# ---------------------------------------------------------------------------
OPCODE_GAS_COSTS = defaultdict(lambda: 10, { # Default cost 10
    "STOP": 0,
    "ADD": 15,
    "SUB": 15,
    "MUL": 20,
    "DIV": 20,
    "MOD": 20,
    "EXP": 50, # High cost for exp
    "LT": 15,
    "GT": 15,
    "LTE": 15,
    "GTE": 15,
    "EQ": 15,
    "NE": 15,
    "AND": 15,
    "OR": 15,
    "POP": 10,
    "PUSH": 10,
    "LOAD": 20,
    "STORE": 50, # Storage write is expensive
    "LOAD_INDEX": 20,
    "STORE_INDEX": 100, # Storage write is expensive
    "JUMP": 30,
    "JUMP_IF_FALSE": 30,
    "CALL": 100, # Base cost for call
    "EXT_CALL": 500, # Expensive external call
    "RETURN": 10,
    "REVERT": 10,
    "EMIT": 100, # Logs are costly
    "SHA256": 100,
    "ECRECOVER": 500,
    "MAKE_ARRAY": 50,
    "INIT_MAP": 50,
    "INIT_VAR": 20,
})


# ---------------------------------------------------------------------------
#                    2.  Byte‑code encode / decode helpers
# ---------------------------------------------------------------------------
def generate_numerical_bytecode(asm: List[Tuple[str, Any]]) -> List[int]:
    def _encode_typed_operand(op: Any) -> List[int]:
        """Encode a single operand with an explicit type tag."""
        if isinstance(op, bool):
            return [TYPE_BOOL, 1 if op else 0]
        if isinstance(op, int):
            return [TYPE_INT, op & 0xFFFFFFFF]
        if op is None:
            return [TYPE_NONE]
        # Default to string encoding
        s = op if isinstance(op, str) else str(op)
        return [TYPE_STRING, *s.encode(), 0]

    out: List[int] = []
    for ins in asm:
        opcode_name = ins[0]
        out.append(OPCODES[opcode_name])
        for op in ins[1:]:
            # PUSH is the only opcode that can take mixed operand types, so tag it
            if opcode_name == "PUSH":
                out.extend(_encode_typed_operand(op))
                continue
            if isinstance(op, bool):
                out.append(1 if op else 0)
            elif isinstance(op, int):
                out.append(op & 0xFFFFFFFF)
            elif isinstance(op, str):
                out.extend(op.encode())
                out.append(0)
            else:
                out.append(0)
    return out


def decode_hex_bytecode(b: List[int]) -> str:
    return " ".join(f"{x:02X}" for x in b)


def encode_hex_bytecode(hex_str: str) -> List[int]:
    """Convert hex bytecode string back to numerical bytecode list"""
    # Remove whitespace and split into pairs
    hex_str = hex_str.replace(" ", "").replace("\n", "")
    return [int(hex_str[i:i+2], 16) for i in range(0, len(hex_str), 2)]


def decode_numerical_bytecode(bytecode: List[int]) -> List[Tuple[str, Any]]:
    """Convert numerical bytecode back to tuple-based bytecode format"""
    # Create reverse opcode map
    REVERSE_OPCODES = {v: k for k, v in OPCODES.items()}
    
    # Define operand signatures for each opcode (name, count, types)
    # 's' = string, 'i' = int, 'b' = bool
    OPCODE_SIGNATURES = {
        "CONTRACT_START": ["s"],
        "CONTRACT_END": ["s"],
        "INIT_VAR": ["s", "s"],
        "INIT_MAP": ["s", "s"],
        "INIT_NESTED_MAP": ["s", "s"],
        "INIT_ARRAY": ["s", "s"],
        "EVENT_DECLARE": ["s"],
        "EVENT_PARAM": ["s", "s"],
        "EVENT_END": [],
        "FUNC_START": ["s"],
        "PARAM": ["s", "s"],
        "SET_VISIBILITY": ["s"],
        "SET_PAYABLE": ["b"],
        "SET_MUTABILITY": ["b"],
        "SET_PURE": ["b"],
        "SET_WALLET": ["b"],
        "SET_RETURN_TYPE": ["s"],
        "CALL": ["s", "i"],
        "EXT_CALL": ["s", "i"],
        "RETURN": [],
        "EMIT": ["s", "i"],
        "JUMP_IF_FALSE": ["i"],
        "JUMP": ["i"],
        "LOAD_MSG_SENDER": [],
        "LOAD_MSG_VALUE": [],
        "REQUIRE": [],
        "REQUIRE_WITH_MESSAGE": [],
        "REVERT": [],
        "REVERT_WITH_MESSAGE": [],
        "AND": [],
        "OR": [],
        "SET_REQUIRED_PRINCIPAL": ["s"],
        "LOAD_MSG_APP": [],
        "LOAD_MSG_TYPE": [],
        "LOAD": ["s"],
        "STORE": ["s"],
        "LOAD_INDEX": [],
        "STORE_INDEX": [],
        "LOAD_PROPERTY": ["s"],
        "STORE_PROPERTY": ["s"],
        "MAKE_ARRAY": ["i"],
        "PUSH": [], # Special handled
        "POP": [],
        "ADD": [],
        "SUB": [],
        "MUL": [],
        "DIV": [],
        "MOD": [],
        "EXP": [],
        "EQ": [],
        "NE": [],
        "LT": [],
        "GT": [],
        "LTE": [],
        "GTE": [],
        "AND": [],
        "OR": [],
    }
    
    def read_string(bc, idx):
        """Read null-terminated string from bytecode"""
        chars = []
        while idx < len(bc) and bc[idx] != 0:
            chars.append(chr(bc[idx]))
            idx += 1
        return ''.join(chars), idx + 1  # Skip the null terminator

    def read_typed_operand(bc, idx):
        """Decode a value that was encoded with a type tag (used by PUSH)."""
        if idx >= len(bc):
            raise ValueError("Unexpected end of bytecode while reading operand")
        type_tag = bc[idx]
        if type_tag in PUSH_TYPE_TAGS:
            idx += 1
            if type_tag == TYPE_STRING:
                return read_string(bc, idx)
            if type_tag == TYPE_INT:
                if idx >= len(bc):
                    raise ValueError("Unexpected end of bytecode reading int operand")
                return bc[idx], idx + 1
            if type_tag == TYPE_BOOL:
                if idx >= len(bc):
                    raise ValueError("Unexpected end of bytecode reading bool operand")
                return bool(bc[idx]), idx + 1
            if type_tag == TYPE_NONE:
                return None, idx
        # Legacy fallback: treat the next bytes as a string starting at current index
        return read_string(bc, idx)
    
    result = []
    i = 0
    while i < len(bytecode):
        opcode_int = bytecode[i]
        i += 1
        
        if opcode_int not in REVERSE_OPCODES:
            raise ValueError(f"Unknown opcode: {opcode_int}")
        
        opcode_name = REVERSE_OPCODES[opcode_int]
        operands = []

        # PUSH uses a tagged operand format because it can carry numbers or strings
        if opcode_name == "PUSH":
            operand, i = read_typed_operand(bytecode, i)
            result.append((opcode_name, operand))
            continue
        
        if opcode_name in OPCODE_SIGNATURES:
            for arg_type in OPCODE_SIGNATURES[opcode_name]:
                if arg_type == 's':
                    # Read string and keep it as-is
                    string_val, i = read_string(bytecode, i)
                    operands.append(string_val)
                elif arg_type == 'i':
                    # Read int (4 bytes, but we stored it directly)
                    operands.append(bytecode[i])
                    i += 1
                elif arg_type == 'b':
                    # Read bool
                    operands.append(bool(bytecode[i]))
                    i += 1
        
        result.append((opcode_name, *operands))
    
    return result


# ---------------------------------------------------------------------------
#                    Convenience functions for bytecode conversion
# ---------------------------------------------------------------------------
def to_hex(bytecode: List[Tuple[str, Any]]) -> str:
    """Convert tuple-based bytecode to hex string"""
    numerical = generate_numerical_bytecode(bytecode)
    return decode_hex_bytecode(numerical)


def from_hex(hex_str: str) -> List[Tuple[str, Any]]:
    """Convert hex string back to tuple-based bytecode"""
    numerical = encode_hex_bytecode(hex_str)
    return decode_numerical_bytecode(numerical)


# ---------------------------------------------------------------------------
#                  3.  Tiny (but now complete) stack VM
# ---------------------------------------------------------------------------
class Principal:
    def __init__(self, kind, id):
        self.kind = kind
        self.id = id
        
    def __hash__(self):
        return hash(self.id)
        
    def __eq__(self, other):
        if isinstance(other, Principal):
            return self.id == other.id
        return self.id == other
        
    def __str__(self):
        return self.id
        
    def __repr__(self):
        return f"Principal({self.kind}, {self.id})"
        
    def get(self, key):
        if key == "kind": return self.kind
        if key == "id": return self.id
        return None

class VirtualMachine:
    # Global registry of deployed contracts: address -> VM instance
    contracts: Dict[str, 'VirtualMachine'] = {}

    def __init__(self, prog: List[Tuple[str, Any]], address: str = None, owner_app: str = None):
        self.prog = prog
        self.ip = 0
        self.stack: List[Any] = []
        self.store: Dict[str, Any] = {}
        self.events: List[Dict] = [] # Captured events
        
        # Gas System
        # Default plenty of gas if not specified for backward compatibility
        self.gas_limit = 1_000_000_000 
        self.gas_used = 0
        
        # New Context Fields
        self.msg_sender = Principal("WALLET", "0xDEADBEEF")
        self.msg_value = 0
        self.msg_app = None # App ID of the caller (if any)
        self.owner_app = owner_app # App ID that owns this contract
        self.sender = "0xDEADBEEF" # Effective address/ID
        
        self.address = address
        self.current_wallet = None  # simple wallet context
        self._wallet_required = False  # flag set per function
        
        # Register if address provided
        if address:
            VirtualMachine.contracts[address] = self
        self.value = 0
        self._params: List[Any] = []  # pending PARAM args

    # ---------------- util -------------
    def _pop(self):
        return self.stack.pop() if self.stack else None

    def _push(self, v):
        self.stack.append(v)

    # ------------- execution -----------
    def execute(self):
        while self.ip < len(self.prog):
            op, *args = self.prog[self.ip]
            
            # Gas Metering
            cost = OPCODE_GAS_COSTS[op]
            self.gas_used += cost
            if self.gas_used > self.gas_limit:
                 raise Exception(f"Gas Limit Exceeded: Used {self.gas_used} > Limit {self.gas_limit}")
            
            getattr(self, f"op_{op}", self._nop)(*args)
            self.ip += 1

    def call_function(self, name: str, args: List[Any], wallet: Any = None):
        self._params = args[:]
        self.stack.clear()
        # wallet can be provided; if omitted, keep existing (for nested calls)
        saved_wallet = self.current_wallet
        saved_msg_sender = self.msg_sender
        
        if wallet is not None:
            self.current_wallet = wallet
            # Set msg_sender from wallet
            if isinstance(wallet, str):
                self.msg_sender = Principal("WALLET", wallet)
            elif isinstance(wallet, Principal):
                self.msg_sender = wallet
        elif self.sender:
            # Fallback to sender if no wallet provided
            if isinstance(self.sender, str):
                self.msg_sender = Principal("WALLET", self.sender)
            else:
                self.msg_sender = self.sender
                
        self._wallet_required = False
        try:
            start = next(
                i
                for i, (o, *a) in enumerate(self.prog)
                if o == "FUNC_START" and a[0] == name
            )
        except StopIteration:
            raise Exception(f"Function '{name}' not found")
            
        saved = self.ip
        self.ip = start
        try:
            self.execute()
            if self.stack:
                return self.stack[-1]
            return None
        finally:
            self.ip = saved
            self.current_wallet = saved_wallet
            self.msg_sender = saved_msg_sender
            self._wallet_required = False

    def run_contract_initialization(self):
        while self.ip < len(self.prog):
            op, *args = self.prog[self.ip]
            if op == "FUNC_START":
                break
            getattr(self, f"op_{op}", self._nop)(*args)
            self.ip += 1

    # ------------- opcode impl ---------
    def _nop(self, *a):
        pass

    # initialisers
    def op_INIT_VAR(self, n, t):
        self.store[n] = None

    def op_INIT_MAP(self, n, t):
        self.store[n] = defaultdict(int)

    def op_INIT_NESTED_MAP(self, n, t):
        self.store[n] = defaultdict(lambda: defaultdict(int))

    def op_INIT_ARRAY(self, n, t):
        self.store[n] = []

    # stack
    def op_PUSH(self, v):
        self._push(v)

    def op_POP(self):
        self._pop()

    # load / store variables
    def op_LOAD(self, n):
        self._push(self.store if n == "this" else self.store.get(n))

    def op_STORE(self, n):
        self.store[n] = self._pop()

    # PARAM grabs next arg rather than stack
    def op_PARAM(self, n, t):
        if self._params:
            self._push(self._params.pop(0))

    # property access on dict‑like
    def op_LOAD_PROPERTY(self, p):
        obj = self._pop()
        # Handle None gracefully or raise?
        if obj is None:
             self._push(None)
             return
        if isinstance(obj, list) and p == "length":
            self._push(len(obj))
            return
        self._push(obj.get(p))

    def op_STORE_PROPERTY(self, p):
        obj = self._pop()
        val = self._pop()
        if isinstance(obj, dict):
            obj[p] = val
        else:
            raise TypeError("STORE_PROPERTY on non‑dict")

    def op_MAKE_ARRAY(self, n):
        elements = [self._pop() for _ in range(n)][::-1]
        self._push(elements)

    # map index access
    def op_LOAD_INDEX(self):
        idx = self._pop()
        if isinstance(idx, Principal):
            idx = idx.id
        mp = self._pop()
        
        # Handle dicts (Maps) safely - lost defaultdict behavior on restore
        if isinstance(mp, dict):
            self._push(mp.get(idx, 0))
        else:
            # Arrays / Lists
            self._push(mp[idx])

    def op_STORE_INDEX(self):
        idx = self._pop()
        if isinstance(idx, Principal):
            idx = idx.id
        mp = self._pop()
        val = self._pop()
        if isinstance(mp, list):
            mp[idx] = val
        elif isinstance(mp, dict):
            mp[idx] = val
        else:
            raise TypeError("STORE_INDEX on non‑dict or list")
        # print(f"DEBUG: STORE_INDEX key={idx} val={val} map_id={id(mp)}")

    # arithmetic / logic
    # arithmetic / logic
    UINT256_MOD = 2**256

    def _to_uint256(self, val):
        return val % self.UINT256_MOD

    def op_ADD(self):
        b = self._pop()
        a = self._pop()
        self._push(self._to_uint256(a + b))

    def op_SUB(self):
        b = self._pop()
        a = self._pop()
        self._push(self._to_uint256(a - b))

    def op_MUL(self):
        b = self._pop()
        a = self._pop()
        self._push(self._to_uint256(a * b))

    def op_DIV(self):
        b = self._pop()
        a = self._pop()
        if b == 0:
            raise Exception("Division by zero")
        self._push(self._to_uint256(a // b))

    def op_MOD(self):
        b = self._pop()
        a = self._pop()
        if b == 0:
            raise Exception("Modulo by zero")
        self._push(self._to_uint256(a % b))

    def op_EXP(self):
        b = self._pop()
        a = self._pop()
        self._push(pow(a, b, self.UINT256_MOD))

    def op_AND(self):
        b = self._pop()
        a = self._pop()
        self._push(bool(a) and bool(b))

    def op_OR(self):
        b = self._pop()
        a = self._pop()
        self._push(bool(a) or bool(b))

    def op_EQ(self):
        b = self._pop()
        a = self._pop()
        self._push(a == b)

    def op_NE(self):
        b = self._pop()
        a = self._pop()
        self._push(a != b)

    def op_LT(self):
        b = self._pop()
        a = self._pop()
        self._push(a < b)

    def op_GT(self):
        b = self._pop()
        a = self._pop()
        self._push(a > b)

    def op_LTE(self):
        b = self._pop()
        a = self._pop()
        self._push(a <= b)

    def op_GTE(self):
        b = self._pop()
        a = self._pop()
        self._push(a >= b)

    # call / require
    def op_CALL(self, f, n):
        args = [self._pop() for _ in range(n)][::-1]
        if f == "require":
            cond, msg = args
            if not cond:
                print(f"[VM] REQUIRE FAILED: {msg}")
                self.ip = len(self.prog)

    # emit
    def op_EMIT(self, ev, n):
        [self._pop() for _ in range(n)]
        print(f"[VM] EMIT {ev}")

    # msg.*
    def op_LOAD_MSG_SENDER(self):
        # print(f"DEBUG: LOAD_MSG_SENDER {self.msg_sender}")
        self._push(self.msg_sender)

    def op_LOAD_MSG_VALUE(self):
        self._push(self.value)
        
    def op_LOAD_MSG_APP(self):
        self._push(self.msg_app)
        
    def op_LOAD_MSG_TYPE(self):
        self._push(self.msg_sender.kind)

    # control / misc
    def op_CALL(self, name, arg_count):
        # Pop args from stack
        args = []
        for _ in range(arg_count):
            args.append(self._pop())
        args.reverse()
        
        # Save current params
        old_params = self._params
        old_wallet_required = self._wallet_required
        self._params = args
        self._wallet_required = False
        
        # Find function start
        try:
            start = next(
                i
                for i, (o, *a) in enumerate(self.prog)
                if o == "FUNC_START" and a[0] == name
            )
        except StopIteration:
            raise Exception(f"Function '{name}' not found")
        
        # Save IP and jump
        saved_ip = self.ip
        self.ip = start
        
        # Execute function
        self.execute()
        
        # Restore IP and params
        self.ip = saved_ip
        self._params = old_params
        self._wallet_required = old_wallet_required

    def op_EXT_CALL(self, method_name, arg_count):
        # Pop args
        args = []
        for _ in range(arg_count):
            args.append(self._pop())
        args.reverse()
        
        # Pop target address
        target_addr = self._pop()
        
        # Find target contract
        target_vm = VirtualMachine.contracts.get(target_addr)
        if not target_vm:
            raise Exception(f"Contract at address {target_addr} not found")
            
        # Set context for call
        prev_sender = target_vm.sender
        prev_msg_sender = target_vm.msg_sender
        prev_msg_app = target_vm.msg_app
        prev_wallet = target_vm.current_wallet
        
        # Update context for external call
        # Msg.sender becomes THIS contract
        # What is the 'kind' of a contract? Let's say 'CONTRACT' or treat as WALLET/APP?
        # For now, let's just say it preserves the original app context but sender is the contract.
        target_vm.sender = self.address 
        target_vm.msg_sender = Principal("CONTRACT", self.address)
        target_vm.msg_app = self.msg_app # Pass through app context?
        
        # Execute function on target VM
        try:
            target_vm.call_function(method_name, args, wallet=self.current_wallet)
        finally:
            # Restore context
            target_vm.sender = prev_sender
            target_vm.msg_sender = prev_msg_sender
            target_vm.msg_app = prev_msg_app
            target_vm.current_wallet = prev_wallet

    def op_RETURN(self):
        self.ip = len(self.prog)

    def op_REVERT(self):
        self.ip = len(self.prog)

    def op_REVERT_WITH_MESSAGE(self):
        self.ip = len(self.prog)

    def op_JUMP_IF_FALSE(self, target):
        val = self._pop()
        if not val:
            self.ip = target - 1

    def op_JUMP(self, target):
        self.ip = target - 1

    def op_EVENT_DECLARE(self, *a):
        pass

    def op_EVENT_PARAM(self, *a):
        pass

    def op_EVENT_END(self):
        pass

    def op_FUNC_START(self, *a):
        pass

    def op_SET_VISIBILITY(self, *a):
        pass

    def op_SET_PAYABLE(self, *a):
        pass

    def op_SET_MUTABILITY(self, *a):
        pass

    def op_SET_PURE(self, *a):
        pass

    def op_SET_WALLET(self, requires):
        # Legacy support, maybe map to SET_REQUIRED_PRINCIPAL "WALLET"
        if requires:
             self.op_SET_REQUIRED_PRINCIPAL("WALLET")

    def op_SET_REQUIRED_PRINCIPAL(self, principal_type):
        # 1. Check Principal Type
        if self.msg_sender.kind != principal_type:
             print(f"[VM] Access Denied: Requires {principal_type}, got {self.msg_sender.kind}")
             self.ip = len(self.prog)
             raise Exception(f"Access Denied: Requires {principal_type}")

        # 2. Check App Isolation (for APP and USER types)
        # If the function requires APP or USER, the caller's App ID must match the Contract's Owner App ID.
        if principal_type in ["APP", "USER"]:
            if self.owner_app and self.msg_app != self.owner_app:
                print(f"[VM] Access Denied: App Isolation Mismatch (Owner: {self.owner_app}, Caller: {self.msg_app})")
                self.ip = len(self.prog)
                raise Exception(f"Access Denied: App Isolation Mismatch")

    def op_SET_RETURN_TYPE(self, *a):
        pass

    def op_FUNC_END(self, *a):
        self.ip = len(self.prog)

    def op_EMIT(self, event_name, arg_count):
        args = []
        for _ in range(arg_count):
            args.append(self._pop())
        args.reverse()
        
        self.events.append({
            "name": event_name,
            "args": args,
            "contract": self.address
        })

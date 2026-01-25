import re
from .lang_ast import *


def format_as_asm(bytecode):
    # Header for the ASM-like output
    asm_output = ";; ASM-like Output of Bytecode\n"

    # Loop through each bytecode instruction and format it
    for instruction in bytecode:
        opcode = instruction[0]
        operands = ", ".join(str(op) for op in instruction[1:])

        # Adding a simple description/comment for each opcode
        if opcode == "CONTRACT_START":
            asm_output += f"{opcode} {operands}\n"
        elif opcode == "INIT_MAP":
            asm_output += f"{opcode} {operands}\n"
        elif opcode == "INIT_NESTED_MAP":
            asm_output += f"{opcode} {operands}\n"
        elif opcode == "INIT_VAR":
            asm_output += f"{opcode} {operands}\n"
        elif opcode == "EVENT_DECLARE":
            asm_output += f"{opcode} {operands}\n"
        elif opcode == "EVENT_PARAM":
            asm_output += f"{opcode} {operands}\n"
        elif opcode == "EVENT_END":
            asm_output += f"{opcode}\n"
        elif opcode == "FUNC_START":
            asm_output += f"{opcode} {operands}\n"
        elif opcode == "PARAM":
            asm_output += f"{opcode} {operands}\n"
        elif opcode == "FUNC_END":
            asm_output += f"{opcode} {operands}\n"
        elif opcode == "LOAD":
            asm_output += f"{opcode} {operands}\n"
        elif opcode == "STORE":
            asm_output += f"{opcode} {operands}\n"
        elif opcode == "CALL":
            asm_output += f"{opcode} {operands}\n"
        elif opcode == "RETURN":
            asm_output += f"{opcode}\n"
        elif opcode == "PUSH":
            asm_output += f"{opcode} {operands}\n"
        elif opcode == "POP":
            asm_output += f"{opcode}\n"
        elif opcode == "EMIT":
            asm_output += f"{opcode} {operands}\n"
        elif opcode == "JUMP_IF_FALSE":
            asm_output += f"{opcode} {operands[0]}\n"
        elif opcode == "JUMP":
            asm_output += f"{opcode} {operands[0]}\n"
        elif opcode == "LOAD_MSG_SENDER":
            asm_output += f"{opcode}\n"
        elif opcode == "LOAD_MSG_VALUE":
            asm_output += f"{opcode}\n"
        elif opcode == "REQUIRE":
            asm_output += f"{opcode}\n"
        elif opcode == "REQUIRE_WITH_MESSAGE":
            asm_output += f"{opcode}\n"
        elif opcode == "REVERT":
            asm_output += f"{opcode}\n"
        elif opcode == "REVERT_WITH_MESSAGE":
            asm_output += f"{opcode}\n"
        else:
            asm_output += f"{opcode} {operands}\n"

    return asm_output


# Define a Type class to handle complex types like nested maps
class Type:
    def __init__(self, type_str):
        self.type_str = type_str
        self.key_type = None
        self.value_type = None
        self.parse_type()

    def parse_type(self):
        if "Map<" in self.type_str:
            match = re.match(r"Map<(.+?),\s*(.+?)>$", self.type_str.strip())
            if match:
                self.key_type = Type(match.group(1))
                self.value_type = Type(match.group(2))

    def is_map(self):
        return "Map<" in self.type_str

    def is_nested_map(self):
        return self.is_map() and self.value_type and self.value_type.is_map()

    def is_array(self):
        return self.type_str.endswith("[]")


class Compiler:
    def __init__(self, ast):
        self.ast = ast
        self.bytecode = []
        self.label_count = 0
        self.labels = {}
        self.pending_jumps = []
        self.variable_stack = [{}]  # Stack for variable scopes
        
        # Contract inheritance tracking
        self.contracts = {}  # contract_name -> ContractDeclaration node
        self.current_contract = None  # Current contract being compiled
        self.last_contract_start_label = None # Label of the last compiled contract (entry point)

    def enter_scope(self):
        self.variable_stack.append({})

    def exit_scope(self):
        self.variable_stack.pop()

    def declare_variable(self, name, vartype):
        self.variable_stack[-1][name] = vartype

    def get_variable(self, name):
        for scope in reversed(self.variable_stack):
            if name in scope:
                return scope[name]
        raise Exception(f"Undefined variable: {name}")

    def new_label(self):
        label = f"LABEL_{self.label_count}"
        self.label_count += 1
        return label

    def define_label(self, label):
        self.labels[label] = len(self.bytecode)

    def emit_with_label_resolution(self, opcode, label, *operands):
        self.pending_jumps.append((len(self.bytecode), label))
        self.bytecode.append((opcode, label, *operands))

    def finalize_jumps(self):
        for jump_index, label in self.pending_jumps:
            if label not in self.labels:
                raise Exception(f"Undefined label: {label}")
            # Replace the label with the actual bytecode address
            self.bytecode[jump_index] = (
                *self.bytecode[jump_index][:1],
                self.labels[label],
                *self.bytecode[jump_index][2:],
            )

    def compile(self):
        # Pass 1: Register all contracts
        self.register_contracts(self.ast)
        
        # Emit jump to entry point (will be resolved to the last contract)
        entry_jump_label = self.new_label()
        self.emit_with_label_resolution("JUMP", entry_jump_label)
        
        # Pass 2: Compile
        self.visit(self.ast)
        
        # Resolve the entry jump to the last compiled contract
        if self.last_contract_start_label:
             self.labels[entry_jump_label] = self.labels[self.last_contract_start_label]
        
        self.finalize_jumps()
        return self.bytecode

    def register_contracts(self, node):
        if isinstance(node, Program):
            for stmt in node.statements:
                if isinstance(stmt, ContractDeclaration):
                    self.contracts[stmt.name] = stmt
        elif isinstance(node, ContractDeclaration):
            self.contracts[node.name] = node

    def visit(self, node):
        if isinstance(node, list):
            for item in node:
                self.visit(item)
            return

        method_name = "visit_" + type(node).__name__
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def emit(self, opcode, *operands):
        self.bytecode.append((opcode, *operands))

    # def new_label(self):
    #     self.label_count += 1
    #     return f"LABEL_{self.label_count}"

    def generic_visit(self, node):
        raise Exception(f"No visit_{type(node).__name__} method")

    def visit_Program(self, node):
        # Only compile the last contract as the entry point
        # Dependencies are handled by visit_ContractDeclaration inclusion logic
        if not node.statements:
            return
            
        # Find the last contract declaration
        last_contract = None
        for statement in reversed(node.statements):
            if isinstance(statement, ContractDeclaration):
                last_contract = statement
                break
        
        if last_contract:
            self.visit(last_contract)
        else:
            # Fallback for scripts without contracts (if any)
            for statement in node.statements:
                self.visit(statement)

    def visit_ImportDeclaration(self, node):
        # Imports are type-only for now; they don't emit bytecode.
        return

    def visit_ContractDeclaration(self, node):
        # Register this contract for parent lookups
        self.contracts[node.name] = node
        self.current_contract = node
        
        # Define start label for this contract
        contract_start_label = self.new_label()
        self.define_label(contract_start_label)
        self.last_contract_start_label = contract_start_label
        
        self.emit("CONTRACT_START", node.name)
        
        # Flatten inheritance: Emit parent variables and functions FIRST
        ancestors = self.get_linearized_parents(node)
        
        # 1. Emit variables for all ancestors + self
        for ancestor in ancestors:
            self.emit_contract_components(ancestor, (VariableDeclaration,))
        self.emit_contract_components(node, (VariableDeclaration,))
        
        # 2. Emit events for all ancestors + self
        for ancestor in ancestors:
            self.emit_contract_components(ancestor, (EventDeclaration,))
        self.emit_contract_components(node, (EventDeclaration,))
        
        # 3. Emit functions for Self then Ancestors (Reverse order for virtual dispatch)
        # Because VM finds the first FUNC_START matching the name, we want Child's functions to appear first.
        
        self.emit_contract_components(node, (FunctionDeclaration, ConstructorDeclaration))
        
        for ancestor in reversed(ancestors):
            saved_contract = self.current_contract
            self.current_contract = ancestor
            self.emit_contract_components(ancestor, (FunctionDeclaration, ConstructorDeclaration))
            self.current_contract = saved_contract

        # 4. Generate Getters for Public Variables
        for item in node.body:
             if isinstance(item, VariableDeclaration) and item.visibility == "public":
                 self.generate_public_getter(item)
            
        self.emit("CONTRACT_END", node.name)
        
        self.current_contract = None

    def get_linearized_parents(self, node):
        parents = []
        for parent_name in node.parents:
            if parent_name in self.contracts:
                parent_node = self.contracts[parent_name]
                parents.extend(self.get_linearized_parents(parent_node))
                parents.append(parent_node)
            else:
                 # In a real compiler, we might error here, but for now assume it might be defined later?
                 # But we did a registration pass, so it should be there.
                 raise Exception(f"Parent contract {parent_name} not found")
        
        # Remove duplicates preserving order
        unique_parents = []
        seen = set()
        for p in parents:
            if p.name not in seen:
                unique_parents.append(p)
                seen.add(p.name)
        return unique_parents

    def emit_contract_components(self, node, types):
        for component in node.body:
            if isinstance(component, types):
                self.visit(component)

    def visit_InterfaceDeclaration(self, node):
        # Interfaces don't emit bytecode, they are just for type checking (if we had it)
        pass

    def visit_ConstructorDeclaration(self, node):
        # Treat constructor as a special function named "__constructor__"
        # Emit namespaced version: ContractName____constructor__
        self.emit("FUNC_START", f"{self.current_contract.name}____constructor__")
        # Emit global alias (last one wins, so Child's constructor becomes the main entry point)
        self.emit("FUNC_START", "__constructor__")
        
        self.enter_scope()

        # Handle parameters
        for param_type, param_name in node.params:
            self.emit("PARAM", param_name, param_type)
            self.declare_variable(param_name, param_type)
            self.emit("STORE", param_name)

        # Emit parent constructor calls (from header, Solidity-style)
        for parent_name, args in node.parent_calls:
            # Push arguments
            for arg in args:
                self.visit(arg)
            # Call the parent constructor
            self.emit("CALL", f"{parent_name}____constructor__", len(args))
            # Discard return value
            self.emit("POP")

        # Process the constructor body
        for statement in node.body:
            self.visit(statement)

        self.exit_scope()
        self.emit("FUNC_END")

    def find_parent_function(self, contract, function_name):
        # Search ancestors in reverse order (closest parent first)
        ancestors = self.get_linearized_parents(contract)
        for parent in reversed(ancestors):
            for item in parent.body:
                if isinstance(item, FunctionDeclaration) and item.name == function_name:
                    return item
        return None

    def visit_FunctionDeclaration(self, node):
        # Validation: Check for override/virtual correctness
        if self.current_contract:
             overridden_func = self.find_parent_function(self.current_contract, node.name)
             
             if overridden_func:
                 # Case 1: Overriding a function
                 if not node.modifiers.get("is_override", False):
                     raise Exception(f"Function '{node.name}' in contract '{self.current_contract.name}' overrides function in parent but is missing 'override' modifier.")
                 if not overridden_func.modifiers.get("is_virtual", False):
                     raise Exception(f"Function '{node.name}' in contract '{self.current_contract.name}' overrides function '{overridden_func.name}' which is not marked 'virtual'.")
             else:
                 # Case 2: Not overriding anything
                 if node.modifiers.get("is_override", False):
                     raise Exception(f"Function '{node.name}' in contract '{self.current_contract.name}' marked 'override' but does not override any parent function.")

        # Emit namespaced version: ContractName__MethodName
        self.emit("FUNC_START", f"{self.current_contract.name}__{node.name}")
        # Emit global alias (last one wins, so Child overrides Parent)
        self.emit("FUNC_START", node.name)
        
        self.enter_scope()

        # Handle function modifiers
        self.emit("SET_VISIBILITY", node.modifiers.get("visibility", "public"))
        self.emit("SET_PAYABLE", node.modifiers.get("is_payable", False))
        self.emit("SET_MUTABILITY", node.modifiers.get("is_view", False))
        self.emit("SET_PURE", node.modifiers.get("is_pure", False))
        
        # Handle Principal Modifiers
        if node.modifiers.get("requires_wallet", False):
             self.emit("SET_REQUIRED_PRINCIPAL", "WALLET")
        elif node.modifiers.get("requires_user", False):
             self.emit("SET_REQUIRED_PRINCIPAL", "USER")
        elif node.modifiers.get("requires_app", False):
             self.emit("SET_REQUIRED_PRINCIPAL", "APP")

        # Handle parameters
        for param_type, param_name in node.params:
            self.emit("PARAM", param_name, param_type)
            self.declare_variable(param_name, param_type)
            self.emit("STORE", param_name)

        # Process the function body
        for statement in node.body:
            self.visit(statement)

        # Handle return type
        if node.return_type:
            self.emit("SET_RETURN_TYPE", node.return_type)

        self.exit_scope()
        self.emit("FUNC_END")

    def visit_ReturnStatement(self, node):
        if node.expression:
            self.visit(node.expression)
        self.emit("RETURN")

    def visit_VariableDeclaration(self, node):
        # This uses the Type class to determine the type and handle nested types
        type_info = Type(node.vartype)

        # Handle nested maps
        if type_info.is_nested_map():
            self.emit("INIT_NESTED_MAP", node.name, node.vartype)
        # Handle simple maps
        elif type_info.is_map():
            self.emit("INIT_MAP", node.name, node.vartype)
        # Handle arrays
        elif type_info.is_array():
            self.emit("INIT_ARRAY", node.name, node.vartype)
        # Handle simple data types (e.g., Integer, String)
        else:
            self.emit("INIT_VAR", node.name, node.vartype)

        # If the variable has an initial value, process it
        if node.value:
            self.visit(node.value)
            self.emit("STORE", node.name)
            # For local variables in functions, clean the stack
            if len(self.variable_stack) > 1:  # In a function scope
                self.emit("POP")

    def generate_public_getter(self, node):
        """Generates a public getter function for a public state variable."""
        type_info = Type(node.vartype)
        params = []
        
        # Determine parameters based on type (handle nesting)
        # We need to traverse the type structure to find all keys/indices
        # Since Type class is simple, we'll do a best-effort traversal
        
        current_type_str = node.vartype
        depth = 0
        
        while True:
            curr_t = Type(current_type_str)
            if curr_t.is_map():
                # Map<Key, Value>
                # We need the key type string. Type class parses it into .key_type (Type object)
                # We need the string representation of the key type
                key_type_obj = curr_t.key_type
                # Reconstruct string from Type object? Type object stores type_str
                key_type_str = key_type_obj.type_str
                
                param_name = f"key_{depth}"
                params.append((key_type_str, param_name))
                
                # Go deeper into value
                current_type_str = curr_t.value_type.type_str
                depth += 1
            elif curr_t.is_array():
                # Array
                param_name = f"index_{depth}"
                params.append(("Integer", param_name))
                
                # Go deeper: Array element type is type_str[:-2]
                current_type_str = current_type_str[:-2]
                depth += 1
            else:
                # Base type reached
                break
                
        # Emit Function
        # Namespaced
        self.emit("FUNC_START", f"{self.current_contract.name}__{node.name}")
        # Global
        self.emit("FUNC_START", node.name)
        
        self.enter_scope()
        
        # Modifiers
        self.emit("SET_VISIBILITY", "public")
        self.emit("SET_MUTABILITY", True) # is_view
        
        # Parameters
        for p_type, p_name in params:
            self.emit("PARAM", p_name, p_type)
            self.declare_variable(p_name, p_type)
            self.emit("STORE", p_name)
            
        # Body
        self.emit("LOAD", node.name)
        
        for _, p_name in params:
            self.emit("LOAD", p_name)
            self.emit("LOAD_INDEX")
            
        # Return result
        # Optional: SET_RETURN_TYPE current_type_str
        self.emit("SET_RETURN_TYPE", current_type_str)
        
        self.emit("RETURN")
        self.exit_scope()
        self.emit("FUNC_END")

    def visit_Identifier(self, node):
        self.emit("LOAD", node.name)

    def visit_Assign(self, node):
        self.visit(node.value)
        if isinstance(node.name, Identifier):
            self.emit("STORE", node.name.name)
        elif isinstance(node.name, ArrayAccess):
            self.visit(node.name.array)
            self.visit(node.name.index)
            self.emit("STORE_INDEX")
        elif isinstance(node.name, PropertyAccess):
            self.visit(node.name.object)
            self.emit("STORE_PROPERTY", node.name.property)

    def visit_BinaryExpression(self, node):
        self.visit(node.left)
        self.visit(node.right)
        # Handle both operator characters and token types
        op = node.operator
        if op == "+" or op == "PLUS":
            self.emit("ADD")
        elif op == "-" or op == "MINUS":
            self.emit("SUB")
        elif op == "*" or op == "STAR" or op == "MULTIPLY":
            self.emit("MUL")
        elif op == "/" or op == "SLASH" or op == "DIVIDE":
            self.emit("DIV")
        elif op == "%" or op == "MODULO":
            self.emit("MOD")
        elif op == "**" or op == "POWER":
            self.emit("EXP")
        elif op == "==" or op == "EQ":
            self.emit("EQ")
        elif op == "!=" or op == "NE":
            self.emit("NE")
        elif op == "<" or op == "LT":
            self.emit("LT")
        elif op == ">" or op == "GT":
            self.emit("GT")
        elif op == "<=" or op == "LTE":
            self.emit("LTE")
        elif op == ">=" or op == "GTE":
            self.emit("GTE")

    def visit_Logical(self, node):
        self.visit(node.left)
        self.visit(node.right)
        self.emit(node.operator.upper())

    def visit_Literal(self, node):
        self.emit("PUSH", node.value)

    def visit_ArrayLiteral(self, node):
        for element in node.elements:
            self.visit(element)
        self.emit("MAKE_ARRAY", len(node.elements))

    def visit_FunctionCall(self, node):
        for arg in node.args:
            self.visit(arg)
        self.emit("CALL", node.function.name, len(node.args))

    def visit_PropertyAccess(self, node):
        self.visit(node.object)
        self.emit("LOAD_PROPERTY", node.property)

    def visit_ArrayAccess(self, node):
        self.visit(node.array)
        self.visit(node.index)
        self.emit("LOAD_INDEX")

    def visit_EmitCall(self, node):
        for arg in node.args:
            self.visit(arg)
        self.emit("EMIT", node.event, len(node.args))

    def visit_EventDeclaration(self, node):
        # Begin the event declaration by registering the event with its name and parameters
        self.emit("EVENT_DECLARE", node.name)
        for param in node.params:
            # Assuming params are in the format (type, name)
            self.emit(
                "EVENT_PARAM", param[1], param[0]
            )  # Emit each parameter with its type and name
        self.emit("EVENT_END")  # Optionally mark the end of an event declaration

    def visit_ExpressionStatement(self, node):
        # Visit the expression contained in the expression statement.
        # This evaluates the expression and processes its effects, but the result is not used.
        self.visit(node.expression)
        # Optionally, if your VM or bytecode requires clearing the stack or handling results:
        self.emit("POP")  # This assumes your VM leaves expression results on the stack.

    def visit_IfStatement(self, node):
        # Generate bytecode for condition
        self.visit(node.condition)
        # Emit a conditional jump if false
        jump_if_false = self.new_label()
        self.emit_with_label_resolution("JUMP_IF_FALSE", jump_if_false)

        # Compile the 'then' branch
        self.visit(node.then_branch)
        # Emit a jump to the end of the if statement
        end_if = self.new_label()
        self.emit_with_label_resolution("JUMP", end_if)

        # Define the 'jump_if_false' label
        self.define_label(jump_if_false)

        # Compile 'elif' branches
        for elif_condition, elif_branch in node.elif_branches:
            self.visit(elif_condition)
            elif_jump_if_false = self.new_label()
            self.emit_with_label_resolution("JUMP_IF_FALSE", elif_jump_if_false)
            self.visit(elif_branch)
            self.emit_with_label_resolution("JUMP", end_if)
            self.define_label(elif_jump_if_false)

        # Compile 'else' branch if present
        if node.else_branch:
            self.visit(node.else_branch)

        # Define the 'end_if' label
        self.define_label(end_if)

    def visit_RequireStatement(self, node):
        self.visit(node.condition)
        # If condition is false, revert with message
        if node.message:
            self.visit(node.message)
            self.emit("REQUIRE_WITH_MESSAGE")
        else:
            self.emit("REQUIRE")

    def visit_RevertStatement(self, node):
        if node.message:
            self.visit(node.message)
            self.emit("REVERT_WITH_MESSAGE")
        else:
            self.emit("REVERT")

    def visit_BuiltinVariable(self, node):
        if node.object == "msg":
            if node.property == "sender":
                self.emit("LOAD_MSG_SENDER")
            elif node.property == "value":
                self.emit("LOAD_MSG_VALUE")
            elif node.property == "app":
                self.emit("LOAD_MSG_APP")
            elif node.property == "type":
                self.emit("LOAD_MSG_TYPE")
            else:
                raise Exception(f"Unknown msg property: {node.property}")
        else:
            raise Exception(f"Unknown built-in object: {node.object}")

    def visit_ForLoop(self, node):
        # Emit initializer
        if node.initializer:
            self.visit(node.initializer)
        
        # Loop start label
        loop_start = self.new_label()
        self.define_label(loop_start)
        
        # Emit condition check
        if node.condition:
            self.visit(node.condition)
            loop_end = self.new_label()
            self.emit_with_label_resolution("JUMP_IF_FALSE", loop_end)
        
        # Emit body (could be list or single statement)
        if isinstance(node.body, list):
            for stmt in node.body:
                self.visit(stmt)
        else:
            self.visit(node.body)
        
        # Emit post expression (increment)
        if node.post_expression:
            self.visit(node.post_expression)
            self.emit("POP")  # Discard result
        
        # Jump back to loop start
        self.emit_with_label_resolution("JUMP", loop_start)
        
        # Define loop end
        if node.condition:
            self.define_label(loop_end)

    def visit_WhileLoop(self, node):
        loop_start = self.new_label()
        self.define_label(loop_start)
        
        self.visit(node.condition)
        loop_end = self.new_label()
        self.emit_with_label_resolution("JUMP_IF_FALSE", loop_end)
        
        if isinstance(node.body, list):
            for stmt in node.body:
                self.visit(stmt)
        else:
            self.visit(node.body)
        
        self.emit_with_label_resolution("JUMP", loop_start)
        self.define_label(loop_end)

    def visit_FunctionCall(self, node):
        # Determine function name and type
        if isinstance(node.function, PropertyAccess):
            if isinstance(node.function.object, Identifier) and node.function.object.name == "this":
                 # Internal call: this.method(args)
                 # Push arguments
                 for arg in node.args:
                     self.visit(arg)
                 method_name = node.function.property
                 self.emit("CALL", method_name, len(node.args))
            else:
                 # External call: object.method(args)
                 # Compile object (pushes address)
                 self.visit(node.function.object)
                 # Push arguments
                 for arg in node.args:
                     self.visit(arg)
                 method_name = node.function.property
                 self.emit("EXT_CALL", method_name, len(node.args))
        elif isinstance(node.function, Identifier):
             # Check if it is a parent constructor call
             if self.current_contract and node.function.name in self.current_contract.parents:
                 # It is a parent constructor call
                 for arg in node.args:
                     self.visit(arg)
                 # Call the parent constructor
                 self.emit("CALL", f"{node.function.name}____constructor__", len(node.args))
             # Check if it looks like a cast (e.g. Token(addr))
             # In a real compiler we'd check if the name is a known type.
             # For now, if it has 1 arg and starts with uppercase, assume cast.
             elif len(node.args) == 1 and node.function.name[0].isupper():
                 # It's a cast, the argument is already on stack, just leave it there.
                 # But we need to visit the argument first!
                 self.visit(node.args[0])
             else:
                 # Simple function call
                 for arg in node.args:
                     self.visit(arg)
                 self.emit("CALL", node.function.name, len(node.args))
        else:
             raise Exception(f"Unsupported function call type: {node.function}")

    def visit_SuperCall(self, node):
        """
        Handle super.method() calls - call parent's implementation
        """
        # Push arguments
        for arg in node.args:
            self.visit(arg)
        
        # Find parent contract
        if not self.current_contract or not self.current_contract.parents:
            raise Exception("super call without parent contract")
        
        # For now, use first parent (could be improved for C3 linearization)
        parent_name = self.current_contract.parents[0]
        
        # For super calls, we just call the parent's method directly
        # The method name will be resolved at runtime (or rather, we emit a call to Parent__method)
        # But wait, our VM doesn't support "Parent__method" automatic resolution unless we rename methods in parents.
        # Actually, in Solidity, it's virtual dispatch. 
        # But here, we are compiling to a simple VM.
        # If we want to call parent method specifically, we might need a naming convention.
        # Let's assume for now we just call the method name, but that would be recursive if we are overriding.
        # We need to call the implementation of the parent.
        
        # Strategy: When compiling contracts, we should probably prefix methods with ContractName__ if we want to support this fully,
        # OR we rely on the VM to handle "super".
        # But the VM doesn't know about inheritance hierarchies yet.
        
        # Alternative: Emit a special opcode or use a naming convention.
        # Let's use a naming convention: ParentName__MethodName
        # But we need to ensure the parent's method is actually compiled with that name or accessible.
        # Currently visit_FunctionDeclaration emits "FUNC_START", node.name.
        
        # If we want to support super, we might need to emit methods as "Contract__Method" AND "Method" (for virtual dispatch).
        # Or just "Method" and have super calls look up the parent's implementation.
        
        # Given the current simple VM, let's try to emit a call to "ParentName__methodName".
        # And we need to make sure the parent contract's methods are available.
        # But wait, if we just compile "Parent", it emits "FUNC_START", "methodName".
        
        # To make this work without changing the VM too much:
        # When we compile a contract, we are generating a standalone bytecode.
        # If Child extends Parent, Child's bytecode should include Parent's code?
        # OR we are deploying them separately?
        # Solidity deploys one bytecode blob.
        # So we need to include Parent's code in Child's bytecode.
        
        # Implementation detail: We need to compile Parent's methods into Child's bytecode, 
        # possibly renaming them to allow "super" calls.
        
        # For now, let's just emit CALL to "ParentName__methodName" and assume we'll handle the inclusion/renaming later.
        # Or simpler: Just emit CALL "methodName" and hope for the best? No, that's infinite recursion.
        
        # Let's stick to the plan: Emit CALL "ParentName__methodName".
        # We will need to ensure that when we compile the Child, we also compile the Parent's methods 
        # and give them these specific names (or aliases).
        
        parent_method = f"{parent_name}__{node.method}"
        self.emit("CALL", parent_method, len(node.args))


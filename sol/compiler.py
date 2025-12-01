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


class Compiler:
    def __init__(self, ast):
        self.ast = ast
        self.bytecode = []
        self.label_count = 0
        self.labels = {}
        self.pending_jumps = []
        self.variable_stack = [{}]  # Stack for variable scopes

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
        self.visit(self.ast)
        self.finalize_jumps()
        return self.bytecode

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
        for statement in node.statements:
            self.visit(statement)

    def visit_ImportDeclaration(self, node):
        # Imports are type-only for now; they don't emit bytecode.
        return

    def visit_ContractDeclaration(self, node):
        # contract_start_label = self.new_label()
        self.emit("CONTRACT_START", node.name)
        for component in node.body:
            self.visit(component)
        # contract_end_label = self.new_label()
        self.emit("CONTRACT_END", node.name)

    def visit_InterfaceDeclaration(self, node):
        # Interfaces don't emit bytecode, they are just for type checking (if we had it)
        pass

    def visit_FunctionDeclaration(self, node):
        self.emit("FUNC_START", node.name)
        self.enter_scope()

        # Handle function modifiers
        self.emit("SET_VISIBILITY", node.modifiers.get("visibility", "public"))
        self.emit("SET_PAYABLE", node.modifiers.get("is_payable", False))
        self.emit("SET_MUTABILITY", node.modifiers.get("is_view", False))
        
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
        if node.operator == "+":
            self.emit("ADD")
        elif node.operator == "-":
            self.emit("SUB")
        elif node.operator == "*":
            self.emit("MUL")
        elif node.operator == "/":
            self.emit("DIV")
        elif node.operator == "%":
            self.emit("MOD")
        elif node.operator == "**":
            self.emit("EXP")

    def visit_Logical(self, node):
        self.visit(node.left)
        self.visit(node.right)
        self.emit(node.operator.upper())

    def visit_Literal(self, node):
        self.emit("PUSH", node.value)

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
             # Check if it looks like a cast (e.g. Token(addr))
             # In a real compiler we'd check if the name is a known type.
             # For now, if it has 1 arg and starts with uppercase, assume cast.
             if len(node.args) == 1 and node.function.name[0].isupper():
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


from .lexer import Token


class Node:
    def __init__(self):
        pass

    def __repr__(self):
        return f"{self.__class__.__name__}()"


class Program(Node):
    def __init__(self, statements):
        super().__init__()
        self.statements = statements

    def __repr__(self):
        statements_repr = ",\n".join(repr(stmt) for stmt in self.statements)
        return f"{self.__class__.__name__}([\n{statements_repr}\n])"


class ContractDeclaration(Node):
    def __init__(self, name, body, parents=None):
        super().__init__()
        self.name = name
        self.body = body
        self.parents = parents if parents else []  # List of parent contract names

    def __repr__(self):
        return f"({self.__class__.__name__})({self.body})"


class FunctionDeclaration(Node):

    def __init__(self, name, params, body, modifiers, return_type=None):
        super().__init__()
        self.name = name
        self.params = params
        self.body = body
        self.modifiers = modifiers
        self.return_type = return_type

    def __repr__(self):
        return f"FunctionDeclaration(name={self.name}, params={self.params}, body={self.body}, modifiers={self.modifiers}, return_type={self.return_type})"


class ConstructorDeclaration(Node):
    def __init__(self, params, body, parent_calls=None):
        super().__init__()
        self.params = params
        self.body = body
        self.parent_calls = parent_calls if parent_calls else []  # List of (parent_name, args) tuples

    def __repr__(self):
        return f"ConstructorDeclaration(params={self.params}, body={self.body})"


class EventDeclaration(Node):
    def __init__(self, name, params):
        super().__init__()
        self.name = name
        self.params = params

    def __repr__(self):
        return f"EventDeclaration(name={self.name}, params=[{', '.join(str(param) for param in self.params)}])"


class VariableDeclaration(Node):
    def __init__(self, name, vartype, value, visibility):
        super().__init__()
        self.name = name
        self.vartype = vartype
        self.value = value
        self.visibility = visibility

    def __repr__(self):
        return f"VariableDeclaration(name={self.name}, vartype={self.vartype}, value={self.value}, visibility={self.visibility})"


class BinaryExpression(Node):
    def __init__(self, left, operator, right):
        super().__init__()
        self.left = left
        self.operator = operator
        self.right = right

    def __repr__(self):
        return f"BinaryExpression(left={self.left}, operator={self.operator}, right={self.right})"


class Logical(Node):
    def __init__(self, left, operator, right):
        super().__init__()
        self.left = left
        self.operator = operator
        self.right = right

    def __repr__(self):
        return (
            f"Logical(left={self.left}, operator={self.operator}, right={self.right})"
        )


class UnaryExpression(Node):
    def __init__(self, operator, right):
        super().__init__()
        self.operator = operator
        self.right = right

    def __repr__(self):
        return f"UnaryExpression(operator={self.operator}, right={self.right})"



class Literal(Node):
    def __init__(self, value):
        super().__init__()
        self.value = value

    def __repr__(self):
        return f"Literal(value={self.value})"


class ArrayLiteral(Node):
    def __init__(self, elements):
        super().__init__()
        self.elements = elements

    def __repr__(self):
        return f"ArrayLiteral(elements={self.elements})"


class Identifier(Node):
    def __init__(self, name):
        super().__init__()
        self.name = name

    def __repr__(self):
        return f"Identifier(name={self.name})"


class Assign(Node):
    def __init__(self, name, value):
        super().__init__()
        self.name = name
        self.value = value

    def __repr__(self):
        return f"Assign(name={self.name}, value={self.value})"


class IfStatement(Node):
    def __init__(self, condition, then_branch, elif_branches=None, else_branch=None):
        super().__init__()
        self.condition = condition
        self.then_branch = then_branch
        self.elif_branches = elif_branches if elif_branches else []
        self.else_branch = else_branch

    def __repr__(self):
        return f"IfStatement(condition={self.condition}, then_branch={self.then_branch}, elif_branches={self.elif_branches}, else_branch={self.else_branch})"


class ForLoop(Node):
    def __init__(self, initializer, condition, post_expression, body):
        super().__init__()
        self.initializer = initializer
        self.condition = condition
        self.post_expression = post_expression
        self.body = body

    def __repr__(self):
        return f"ForLoop(initializer={self.initializer}, condition={self.condition}, post_expression={self.post_expression}, body={self.body})"


class WhileLoop(Node):
    def __init__(self, condition, body):
        super().__init__()
        self.condition = condition
        self.body = body

    def __repr__(self):
        return f"WhileLoop(condition={self.condition}, body={self.body})"


class ExpressionStatement(Node):
    def __init__(self, expression):
        super().__init__()
        self.expression = expression

    def __repr__(self):
        return f"ExpressionStatement(expression={self.expression})"


class PropertyAccess:
    def __init__(self, object, property):
        self.object = object
        self.property = property

    def __repr__(self):
        return f"PropertyAccess(object={self.object}, property={self.property})"


class ArrayAccess:
    def __init__(self, array, index):
        self.array = array
        self.index = index

    def __repr__(self):
        return f"ArrayAccess(array={self.array}, index={self.index})"


class FunctionCall:
    def __init__(self, function, args):
        self.function = function
        self.args = args

    def __repr__(self):
        return f"FunctionCall(function={self.function}, args={self.args})"


class EmitCall:
    def __init__(self, event, args):
        self.event = event
        self.args = args

    def __repr__(self):
        return f"EmitCall(event={self.event}, args={self.args})"


class SuperCall:
    def __init__(self, method, args):
        self.method = method
        self.args = args

    def __repr__(self):
        return f"SuperCall(method={self.method}, args={self.args})"


class ReturnStatement(Node):
    def __init__(self, expression):
        super().__init__()
        self.expression = expression

    def __repr__(self):
        return f"ReturnStatement(expression={self.expression})"


class RequireStatement(Node):
    def __init__(self, condition, message=None):
        super().__init__()
        self.condition = condition
        self.message = message

    def __repr__(self):
        return f"RequireStatement(condition={self.condition}, message={self.message})"


class RevertStatement(Node):
    def __init__(self, message=None):
        super().__init__()
        self.message = message

    def __repr__(self):
        return f"RevertStatement(message={self.message})"


class BuiltinVariable(Node):
    def __init__(self, object, property):
        super().__init__()
        self.object = object
        self.property = property

    def __repr__(self):
        return f"BuiltinVariable(object={self.object}, property={self.property})"


class InterfaceDeclaration(Node):
    def __init__(self, name, body):
        super().__init__()
        self.name = name
        self.body = body

    def __repr__(self):
        return f"InterfaceDeclaration(name={self.name}, body={self.body})"


class ImportDeclaration(Node):
    def __init__(self, path):
        super().__init__()
        self.path = path

    def __repr__(self):
        return f"ImportDeclaration(path={self.path})"


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0

    def previous(self):
        # Check that we are not at the beginning to avoid indexing errors
        if self.current > 0:
            return self.tokens[self.current - 1]
        else:
            # Handle the case where previous is called at the start
            return None

    def parse(self):
        return self.parse_program()

    def parse_program(self):
        nodes = []
        try:
            while not self.at_end():
                # print(
                #     f"Current Token: {self.peek().type} at position {self.current}"
                # )  # Before processing
                if self.peek().type == "IMPORT":
                    nodes.append(self.parse_import_declaration())
                elif self.peek().type == "CONTRACT":
                    nodes.append(self.parse_contract_declaration())
                elif self.peek().type == "INTERFACE":
                    nodes.append(self.parse_interface_declaration())
                elif self.peek().type == "EOF":
                    break
                else:
                    raise Exception(
                        f"Unexpected token: {self.peek()}, value: {self.peek().value}"
                    )
                # print(
                #     f"Next Token: {self.peek().type} at position {self.current}"
                # )  # After processing
        except Exception as e:
            print(
                f"Error while parsing. Current token position: {self.current}, token: {self.peek()}"
            )
            raise e
        return Program(nodes)

    def parse_import_declaration(self):
        self.consume("IMPORT", "Expect 'import'.")
        path_token = self.consume("STRING", "Expect import path string.")
        self.consume("SEMICOLON", "Expect ';' after import path.")
        return ImportDeclaration(path_token.value)

    def parse_contract_declaration(self):
        self.consume("CONTRACT", "Expect 'contract' declaration.")
        name = self.consume("ID", "Expect contract name.").value
        
        # Parse inheritance: contract Child is Parent1, Parent2, ...
        parents = []
        if self.match("IS"):
            while True:
                parent_name = self.consume("ID", "Expect parent contract name.").value
                parents.append(parent_name)
                if not self.match("COMMA"):
                    break
        
        self.consume("LBRACE", "Expect '{' before contract body.")
        body = []
        while not self.check("RBRACE"):
            if self.peek().type == "FUNCTION":
                body.append(self.parse_function_declaration())
            elif self.peek().type == "CONSTRUCTOR":
                body.append(self.parse_constructor_declaration())
            elif self.peek().type == "EVENT":
                body.append(self.parse_event_declaration())
            elif self.peek().type in ["PUBLIC", "PRIVATE", "PROTECTED"]:
                body.append(self.parse_member_declaration())
            else:
                raise Exception(f"Unexpected token in contract body: {self.peek()}")
        self.consume("RBRACE", "Expect '}' after contract body.")
        return ContractDeclaration(name, body, parents)

    def parse_interface_declaration(self):
        self.consume("INTERFACE", "Expect 'interface' declaration.")
        name = self.consume("ID", "Expect interface name.").value
        self.consume("LBRACE", "Expect '{' before interface body.")
        body = []
        while not self.check("RBRACE"):
            if self.peek().type == "FUNCTION":
                # Parse function signature only (no body)
                # We can reuse parse_function_declaration but need to handle semicolon instead of block
                func_decl = self.parse_function_declaration(is_interface=True)
                body.append(func_decl)
            else:
                raise Exception(f"Unexpected token in interface: {self.peek()}")
        self.consume("RBRACE", "Expect '}' after interface body.")
        return InterfaceDeclaration(name, body)

    def normalize_base_type(self, type_name: str) -> str:
        """Normalize primitive type names (case-insensitive) to canonical forms."""
        lower = type_name.lower()
        if lower in ("string", "str"):
            return "String"
        if lower in ("integer", "int"):
            return "Integer"
        if lower == "address":
            return "Address"
        return type_name

    def parse_type(self):
        # Handle both ID tokens and special type keywords like ADDRESS
        if self.check("ADDRESS"):
            base_type_raw = self.consume("ADDRESS", "Expected type identifier.").value
        else:
            base_type_raw = self.consume("ID", "Expected base type identifier.").value
        base_type = self.normalize_base_type(base_type_raw)
        if self.match("LT"):
            param_types = self.parse_type_parameters()
            self.consume("GT", "Expected '>' after type parameters.")
            full_type = f"{base_type}<{', '.join(param_types)}>"
        elif self.match("LSQUARE"):
            self.consume("RSQUARE", "Expected ']' after '[' for array type.")
            full_type = f"{base_type}[]"
        else:
            full_type = base_type
        return full_type

    def parse_type_parameters(self):
        types = []
        types.append(self.parse_type())
        while self.match("COMMA"):
            types.append(self.parse_type())
        return types

    def parse_member_declaration(self):
        visibility = self.consume(
            self.peek().type,
            "Expected visibility keyword (public, private, protected).",
        ).value
        vartype = self.parse_type()  # Parse the complex type
        variable_name = self.consume(
            "ID", "Expected variable name after type identifier."
        ).value
        initial_value = None
        if self.match("ASSIGN"):
            initial_value = self.parse_expression()  # Parse the initial value if any
        self.consume("SEMICOLON", "Expected semicolon at end of member declaration.")
        return VariableDeclaration(variable_name, vartype, initial_value, visibility)

    def parse_event_declaration(self):
        self.consume("EVENT", "Expect 'event'.")
        name = self.consume("ID", "Expect event name.").value
        self.consume("LPAREN", "Expect '(' after event name.")
        params = self.parse_parameters()
        if self.check("RPAREN"):
            self.consume("RPAREN", "Expect ')' after parameters.")
        self.consume("SEMICOLON", "Expect ';' after event declaration.")
        return EventDeclaration(name, params)

    def parse_function_call(self, token):
        self.consume("LPAREN", "Expect '(' after function name.")
        params = self.parse_function_parameters()
        self.consume("RPAREN", "Expect ')' after parameters.")
        return FunctionCall(Identifier(token.value), params)

    def parse_function_parameters(self):
        # needs to parse the following inside the function
        # a, b, c
        # a = 1, b, c > 3
        # a && b.length > 1
        arguments = []
        if not self.check("RPAREN"):
            while True:
                # print(self.peek().value)
                arguments.append(self.parse_expression())
                # print(self.peek().value)
                if self.check("COMMA"):
                    self.advance()
                elif self.check("RPAREN"):
                    break
        return arguments

    def parse_emit_call(self):
        self.consume("EMIT", "Expect 'emit'.")
        name = self.consume("ID", "Expect event name.").value
        self.consume("LPAREN", "Expect '(' after event name.")
        params = self.parse_function_parameters()
        # print(params)
        self.consume("RPAREN", "Expect ')' after parameters.")
        return EmitCall(name, params)

    def parse_constructor_declaration(self):
        self.consume("CONSTRUCTOR", "Expect 'constructor'.")
        self.consume("LPAREN", "Expect '(' after constructor.")
        params = self.parse_parameters()
        # self.consume("RPAREN", "Expect ')' after parameters.") # parse_parameters consumes RPAREN
        
        # Parse parent constructor calls (Solidity style): constructor(params) Parent1(args) Parent2(args)
        parent_calls = []
        while not self.check("LBRACE"):
            # Check if it's an identifier (parent contract name)
            if self.check("ID"):
                parent_name = self.advance().value
                self.consume("LPAREN", f"Expect '(' after parent constructor '{parent_name}'.")
                
                # Parse arguments
                args = []
                if not self.check("RPAREN"):
                    while True:
                        args.append(self.parse_expression())
                        if not self.match("COMMA"):
                            break
                
                self.consume("RPAREN", "Expect ')' after parent constructor arguments.")
                parent_calls.append((parent_name, args))
            else:
                break  # No more parent calls
        
        self.consume("LBRACE", "Expect '{' before constructor body.")
        body = self.parse_block()
        self.consume("RBRACE", "Expect '}' after constructor body.")
        return ConstructorDeclaration(params, body, parent_calls)

    def parse_function_declaration(self, is_interface=False):
        # print("IN HERE")
        self.consume("FUNCTION", "Expect 'function'.")
        name = self.consume("ID", "Expect function name.").value
        # print("FUNCTION NAME:", name)
        self.consume("LPAREN", "Expect '(' after function name.")
        params = self.parse_parameters()
        # self.consume("RPAREN", "Expect ')' after parameters.")
        modifiers = self.parse_function_modifiers()

        # Check if there is a 'returns' clause
        return_type = None
        if self.match("RETURNS"):
            self.consume("LPAREN", "Expect '(' after 'returns'.")
            # Handle ADDRESS and ID tokens for return type
            if self.check("ADDRESS"):
                return_type = self.normalize_base_type(
                    self.consume("ADDRESS", "Expect return type.").value
                )
            else:
                return_type = self.normalize_base_type(
                    self.consume("ID", "Expect return type.").value
                )
            # print(return_type)
            self.consume("RPAREN", "Expect ')' after return type.")

        if is_interface:
            self.consume("SEMICOLON", "Expect ';' after interface function signature.")
            body = []
        else:
            self.consume("LBRACE", "Expect '{' before function body.")
            body = self.parse_block()
            self.consume("RBRACE", "Expect '}' after function body.")
        return FunctionDeclaration(name, params, body, modifiers, return_type)

    def parse_function_modifiers(self):
        modifiers = {
            "visibility": "public",  # default visibility
            "is_payable": False,
            "is_view": False,
            "is_virtual": False,
            "is_override": False,
            "is_pure": False,
            "requires_wallet": False,
            "requires_user": False,
            "requires_app": False,
        }
        # Check for visibility and other modifiers before the function name
        # print("IN HERE")
        while True:
            # print(self.peek())
            if self.check("PUBLIC"):
                modifiers["visibility"] = "public"
                self.advance()
            elif self.check("PRIVATE"):
                modifiers["visibility"] = "private"
                self.advance()
            elif self.check("PROTECTED"):
                modifiers["visibility"] = "protected"
                self.advance()
            elif self.check("INTERNAL"):
                modifiers["visibility"] = "internal"
                self.advance()
            elif self.check("EXTERNAL"):
                modifiers["visibility"] = "external"
                self.advance()
            elif self.check("PAYABLE"):
                modifiers["is_payable"] = True
                self.advance()
            elif self.check("VIEW"):
                modifiers["is_view"] = True
                self.advance()
            elif self.check("PURE"):
                modifiers["is_pure"] = True
                self.advance()
            elif self.check("VIRTUAL"):
                modifiers["is_virtual"] = True
                self.advance()
            elif self.check("OVERRIDE"):
                modifiers["is_override"] = True
                self.advance()
            elif self.check("WALLET"):
                modifiers["requires_wallet"] = True
                self.advance()
            elif self.check("USER"):
                modifiers["requires_user"] = True
                self.advance()
            elif self.check("APP"):
                modifiers["requires_app"] = True
                self.advance()
            else:
                break
        # print(modifiers)
        return modifiers

    def parse_parameters(self):
        parameters = []
        if not self.check(
            "RPAREN"
        ):  # Check if the next token is not a closing parenthesis
            while True:
                # Handle special type keywords like ADDRESS
                if self.check("ADDRESS"):
                    param_type = self.consume("ADDRESS", "Expected parameter type").value
                else:
                    param_type = self.consume(
                        "ID", "Expected parameter type"
                    ).value  # Expect the type
                param_type = self.normalize_base_type(param_type)
                
                # Allow keywords as parameter names
                if self.check("ID"):
                    param_name = self.consume("ID", "Expected parameter name").value
                elif self.check("USER"):
                    param_name = self.consume("USER", "Expected parameter name").value
                elif self.check("APP"):
                    param_name = self.consume("APP", "Expected parameter name").value
                elif self.check("WALLET"):
                    param_name = self.consume("WALLET", "Expected parameter name").value
                elif self.check("ADDRESS"):
                    param_name = self.consume("ADDRESS", "Expected parameter name").value
                else:
                    raise Exception("Expected parameter name")

                parameters.append(
                    (param_type, param_name)
                )  # Append both type and name to parameters list
                if not self.match("COMMA"):  # If there's no comma, break the loop
                    break
        self.consume(
            "RPAREN", "Expect ')' after parameters."
        )  # Consume the closing parenthesis
        return parameters

    def parse_block(self):
        statements = []
        while not self.check("RBRACE") and not self.at_end():
            statements.append(self.parse_statement())
        return statements

    def parse_statement(self):
        # print(f"DEBUG: parse_statement current token: {self.peek()}")
        if self.check("LBRACE"):
            self.consume("LBRACE", "Expect '{'.")
            statements = self.parse_block()
            self.consume("RBRACE", "Expect '}'.")
            # Return the list wrapped - compiler will handle it
            return statements

        # Check for local variable declaration (Type Name)
        # Case 1: Simple type: ID ID (e.g. Integer i)
        # Case 2: Generic type: ID LT ... (e.g. Map<...> m)
        if self.check("ID") and (
            self.matchAndNextMatch("ID", "ID") or self.matchAndNextMatch("ID", "LT")
        ):
            return self.parse_local_variable_declaration()

        if self.match("RETURN"):
            return self.parse_return_statement()
        elif self.match("IF"):
            return self.parse_if_statement()
        elif self.match("WHILE"):
            return self.parse_while_loop()
        elif self.match("FOR"):
            return self.parse_for_loop()
        elif self.match("REQUIRE"):
            return self.parse_require_statement()
        elif self.match("REVERT"):
            return self.parse_revert_statement()
        else:
            return self.parse_expression_statement()

    def parse_local_variable_declaration(self):
        vartype = self.parse_type()
        name = self.consume("ID", "Expect variable name.").value
        value = None
        if self.match("ASSIGN"):
            value = self.parse_expression()
        self.consume("SEMICOLON", "Expect ';' after variable declaration.")
        # Visibility doesn't matter for locals, use "private" as placeholder
        return VariableDeclaration(name, vartype, value, "private")

    def parse_require_statement(self):
        # REQUIRE already consumed by match() in parse_statement
        self.consume("LPAREN", "Expect '(' after 'require'.")
        condition = self.parse_expression()
        message = None
        if self.match("COMMA"):
            message = self.parse_expression()
        self.consume("RPAREN", "Expect ')' after 'require' arguments.")
        self.consume("SEMICOLON", "Expect ';' after 'require' statement.")
        return RequireStatement(condition, message)

    def parse_revert_statement(self):
        # REVERT already consumed by match() in parse_statement
        message = None
        if self.match("LPAREN"):
            message = self.parse_expression()
            self.consume("RPAREN", "Expect ')' after 'revert' message.")
        self.consume("SEMICOLON", "Expect ';' after 'revert' statement.")
        return RevertStatement(message)

    def parse_return_statement(self):
        # Check if it is just a return or if it returns an expression (RETURN already consumed)
        if self.match("SEMICOLON"):
            return ReturnStatement(None)  # Return statement with no expression
        expression = self.parse_expression()
        self.consume("SEMICOLON", "Expect ';' after return value.")
        return ReturnStatement(expression)

    def parse_if_statement(self):
        # IF already consumed by match() in parse_statement
        self.consume("LPAREN", "Expect '(' after 'if'.")
        condition = self.parse_expression()
        self.consume("RPAREN", "Expect ')' after if condition.")
        then_branch = self.parse_statement()

        # Handle 'else if' and 'else'
        elif_branches = []
        else_branch = None

        while self.match("ELSE"):
            if self.check("IF"):
                self.consume("IF", "Expect 'if' after 'else'.")
                self.consume("LPAREN", "Expect '(' after 'else if'.")
                elif_condition = self.parse_expression()
                self.consume("RPAREN", "Expect ')' after else if condition.")
                elif_then_branch = self.parse_statement()
                elif_branches.append((elif_condition, elif_then_branch))
            else:
                else_branch = self.parse_statement()
                break

        return IfStatement(condition, then_branch, elif_branches, else_branch)

    def parse_while_loop(self):
        # WHILE already consumed by match() in parse_statement
        self.consume("LPAREN", "Expect '(' after 'while'.")
        condition = self.parse_expression()
        self.consume("RPAREN", "Expect ')' after condition.")
        body = self.parse_statement()
        return WhileLoop(condition, body)

    def parse_for_loop(self):
        # FOR already consumed by match() in parse_statement
        self.consume("LPAREN", "Expect '(' after 'for'.")
        # print(f"DEBUG: parse_for_loop initializer check. Token: {self.peek()}")
        initializer = self.parse_statement() if not self.match("SEMICOLON") else None
        # print(f"DEBUG: parse_for_loop condition check. Token: {self.peek()}")
        condition = self.parse_expression() if not self.match("SEMICOLON") else None
        self.consume("SEMICOLON", "Expect ';' after loop condition.")
        increment = self.parse_expression() if not self.match("RPAREN") else None
        self.consume("RPAREN", "Expect ')' after for clauses.")
        body = self.parse_statement()
        return ForLoop(initializer, condition, increment, body)

    def parse_expression_statement(self):
        expr = self.parse_expression()
        self.consume("SEMICOLON", "Expect ';' after expression.")
        return ExpressionStatement(expr)

    def parse_expression(self):
        # print(f"Parsing expression starting at line {self.peek().line}")
        if self.check("EMIT"):
            return self.parse_emit_call()
        return self.parse_assignment()

    def parse_assignment(self):
        expr = self.parse_or()
        # print(expr)
        if self.match("ASSIGN", "PLUSEQUAL", "MINUSEQUAL", "MULTEQUAL", "DIVEQUAL"):
            operator = self.previous().type
            # equals = self.previous()
            # print(f"Debug: Handling ASSIGN at {equals}")
            value = self.parse_assignment()
            if (
                isinstance(expr, Identifier)
                or isinstance(expr, PropertyAccess)
                or isinstance(expr, ArrayAccess)
            ):
                if operator == "ASSIGN":
                    return Assign(expr, value)
                elif operator == "PLUSEQUAL":
                    # Simplify expr += value to expr = expr + value
                    return Assign(expr, BinaryExpression(expr, "+", value))
                elif operator == "MINUSEQUAL":
                    # Simplify expr -= value to expr = expr - value
                    return Assign(expr, BinaryExpression(expr, "-", value))
                elif operator == "MULTEQUAL":
                    # Simplify expr *= value to expr = expr * value
                    return Assign(expr, BinaryExpression(expr, "*", value))
                elif operator == "DIVEQUAL":
                    # Simplify expr /= value to expr = expr / value
                    return Assign(expr, BinaryExpression(expr, "/", value))
            else:
                # print(expr)
                raise Exception("Invalid assignment target.")
        return expr

    def parse_or(self):
        expr = self.parse_and()
        while self.match("OR"):
            operator = self.previous()
            right = self.parse_and()
            expr = Logical(expr, operator.type, right)
        return expr

    def parse_and(self):
        expr = self.parse_equality()
        while self.match("AND"):
            operator = self.previous()
            right = self.parse_equality()
            expr = Logical(expr, operator.type, right)
        return expr

    def parse_equality(self):
        expr = self.parse_comparison()
        # Loop to handle any chained equality/inequality comparisons
        while True:
            if self.match("EQ"):
                operator = self.previous()
                right = self.parse_comparison()
                expr = BinaryExpression(expr, operator.type, right)
            elif self.match("NE"):
                operator = self.previous()
                right = self.parse_comparison()
                expr = BinaryExpression(expr, operator.type, right)
            else:
                break
        return expr

    def parse_comparison(self):
        expr = self.parse_term()
        while self.match("GT", "GTE", "LT", "LTE"):
            operator = self.previous()
            right = self.parse_term()
            expr = BinaryExpression(expr, operator.type, right)
        return expr

    def parse_term(self):
        expr = self.parse_factor()
        while self.match("MINUS", "PLUS"):
            operator = self.previous()
            right = self.parse_factor()
            expr = BinaryExpression(expr, operator.type, right)
        return expr

    def parse_factor(self):
        expr = (
            self.parse_unary()
        )  # Start with parsing a unary expression, which is the highest precedence within a factor.
        while True:
            if self.match("MULT") or self.match("DIV"):
                operator = (
                    self.previous()
                )  # Get the operator token, which could be either MULT or DIV.
                right = (
                    self.parse_unary()
                )  # Parse the next unary expression to serve as the right operand.
                expr = BinaryExpression(
                    expr, operator, right
                )  # Update expr to a new BinaryExpression using the operator directly.
            else:
                break  # Exit the loop if no more MULT or DIV tokens are found.
        return expr  # Return the constructed expression.

    def parse_unary(self):
        if self.match("NOT", "MINUS"):
            operator = self.previous()
            right = self.parse_unary()
            return UnaryExpression(operator.type, right)
        return self.parse_primary()

    def parse_primary(self):
        # print(self.peek().type)
        if self.match("FALSE"):
            return Literal(False)
        if self.match("TRUE"):
            return Literal(True)
        if self.match("NUMBER"):
            val = self.previous().value
            if '.' in val:
                return Literal(float(val))
            else:
                return Literal(int(val))
        if self.match("STRING"):
            return Literal(self.previous().value)
        if self.match("ID", "USER", "APP", "WALLET"):
            # return Identifier(self.previous().value)
            expr = Identifier(self.previous().value)
            while True:
                if self.match("DOT"):
                    if self.check("ID"):
                        property_name = self.consume("ID", "Expected property name").value
                        expr = PropertyAccess(expr, property_name)
                    elif self.check("APP"):
                        property_name = self.consume("APP", "Expected property name").value
                        expr = PropertyAccess(expr, property_name)
                    elif self.check("USER"):
                        property_name = self.consume("USER", "Expected property name").value
                        expr = PropertyAccess(expr, property_name)
                    elif self.check("WALLET"):
                        property_name = self.consume("WALLET", "Expected property name").value
                        expr = PropertyAccess(expr, property_name)
                    else:
                        raise Exception("Expected property name after '.'")
                elif self.match("LSQUARE"):
                    index = self.parse_expression()  # Parse the index expression
                    self.consume("RSQUARE", "Expected ']' after index.")
                    expr = ArrayAccess(expr, index)
                elif self.match("INCREMENT"):
                    # i++ becomes i = i + 1
                    expr = Assign(expr, BinaryExpression(expr, "+", Literal(1)))
                    break
                elif self.match("DECREMENT"):
                    # i-- becomes i = i - 1
                    expr = Assign(expr, BinaryExpression(expr, "-", Literal(1)))
                    break
                elif self.match("LPAREN"):
                    args = []
                    if not self.check("RPAREN"):
                        while True:
                            args.append(self.parse_expression())
                            if not self.match("COMMA"):
                                break
                    self.consume("RPAREN", "Expect ')' after arguments.")
                    expr = FunctionCall(expr, args)
                    # Continue loop to allow chaining (e.g. Cast(addr).call())
                    continue
                else:
                    break  # No more properties or arrays to process
            return expr
        if self.match("LSQUARE"):
            elements = []
            if not self.check("RSQUARE"):
                while True:
                    elements.append(self.parse_expression())
                    if not self.match("COMMA"):
                        break
            self.consume("RSQUARE", "Expect ']' after array elements.")
            return ArrayLiteral(elements)
        if self.match("LPAREN"):
            expr = self.parse_expression()
            self.consume("RPAREN", "Expect ')' after expression.")
            return expr
        if self.match("MSG"):
            # Handle msg.* variables
            self.consume("DOT", "Expect '.' after 'msg'.")
            if self.check("ID"):
                property_name = self.consume("ID", "Expected property name").value
            elif self.check("APP"):
                property_name = self.consume("APP", "Expected property name").value
            elif self.check("USER"):
                property_name = self.consume("USER", "Expected property name").value
            elif self.check("WALLET"):
                property_name = self.consume("WALLET", "Expected property name").value
            else:
                raise Exception("Expected property name after 'msg.'")
            return BuiltinVariable("msg", property_name)
        
        # Handle super.method() calls
        if self.match("SUPER"):
            self.consume("DOT", "Expect '.' after 'super'.")
            method_name = self.consume("ID", "Expect method name after 'super.'.").value
            self.consume("LPAREN", "Expect '(' after super method name.")
            args = self.parse_function_parameters()
            self.consume("RPAREN", "Expect ')' after super method arguments.")
            return SuperCall(method_name, args)
        
        raise Exception(
            f"Expected expression, found '{self.peek().type}' at line {self.peek().line}"
        )

    # Additional utility methods
    def peek(self):
        # Check if the current index is within the bounds of the token list
        if self.current < len(self.tokens):
            return self.tokens[self.current]
        else:
            return Token("EOF", "", -1)

    def consume(self, expected_type, error_message):
        if self.check(expected_type):
            return self.advance()
        else:
            current_token = self.peek()
            raise Exception(
                f"{error_message} Found '{current_token.type}' with value '{current_token.value}' on line {current_token.line}."
            )

    def match(self, *types):
        # if self.check(*types):
        if self.peek().type in types and not self.at_end():
            self.advance()  # Ensure advance is actually moving the current pointer
            # print(
            #     f"Matched {types}, current token now {self.peek().type}"
            # )  # Debug output
            return True
        return False

    def matchAndNextMatch(self, A, B):
        # first make sure the length can go to current + 1
        if self.current + 1 < len(self.tokens):
            if (
                self.tokens[self.current].type == A
                and self.tokens[self.current + 1].type == B
            ):
                return True
        return False

    def check(self, token_type):
        # print(token_type)
        if self.at_end():
            return False
        return self.peek().type == token_type

    def advance(self):
        if not self.at_end():
            self.current += 1
        # print(
        #     f"Advanced to {self.peek().type} at position {self.current}"
        # )  # Debug output
        return self.tokens[self.current - 1]

    def at_end(self):
        return self.current >= len(self.tokens)


# type: ignore

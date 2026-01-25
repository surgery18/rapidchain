import re
from collections import namedtuple


class Token:
    def __init__(self, type, value, line):
        self.type = type
        self.value = value
        self.line = line

    def __repr__(self):
        return f"Token({self.type}, {repr(self.value)}, Line {self.line})"


class Lexer:
    def __init__(self, input):
        self.input = input
        self.tokens = []
        self.current_position = 0
        self.line_num = 1
        self.lines = self.input.splitlines()  # Split the input into lines

    def tokenize(self):
        # Token regex patterns
        token_spec = [
            ("REVERT", r"\brevert\b"),  # 'revert' keyword
            ("MSG", r"\bmsg\b"),  # 'msg' keyword for built-in variables
            ("IMPORT", r"\bimport\b"),  # import keyword
            ("WALLET", r"\bwallet\b"),  # wallet modifier
            ("USER", r"\buser\b"),      # user modifier
            ("APP", r"\bapp\b"),        # app modifier
            ("ADDRESS", r"\baddress\b"),  # address type
            ("IS", r"\bis\b"),  # inheritance keyword
            ("SUPER", r"\bsuper\b"),  # super keyword for parent calls
            ("VIRTUAL", r"\bvirtual\b"),  # virtual keyword for overrideable functions
            ("OVERRIDE", r"\boverride\b"),  # override keyword for overriding functions
            ("CONTRACT", r"\b[Cc]ontract\b"),  # contract keyword (case-insensitive first letter)
            ("CONSTRUCTOR", r"\bconstructor\b"),  # constructor keyword
            ("INTERFACE", r"\b[Ii]nterface\b"),  # interface keyword
            (
                "FUNCTION",
                r"\bfunction\b",
            ),  # Ensuring 'function' is also treated as a reserved keyword
            ("EVENT", r"\bevent\b"),
            ("EMIT", r"\bemit\b"),
            ("NUMBER", r"\d+(\.\d*)?"),  # Integer or decimal number
            ("STRING", r'"[^"\\]*(\\.[^"\\]*)*"'),  # String literals
            ("INTERNAL", r"\binternal\b"),  # Internal visibility
            ("EXTERNAL", r"\bexternal\b"),  # External visibility
            ("PURE", r"\bpure\b"),          # Pure function modifier (no state read/write)
            ("PUBLIC", r"\bpublic\b"),  # Public visibility
            ("PRIVATE", r"\bprivate\b"),  # Private visibility
            ("PROTECTED", r"\bprotected\b"),  # Protected visibility
            ("PAYABLE", r"\bpayable\b"),  # Payable function modifier
            (
                "VIEW",
                r"\bview\b",
            ),  # View function modifier, indicating no state modification
            ("RETURNS", r"\breturns\b"),  # Adding 'returns' as a reserved keyword
            ("RETURN", r"\breturn\b"),  # Adding 'return' as a reserved keyword
            ("IF", r"\bif\b"),
            ("ELSE", r"\belse\b"),
            ("WHILE", r"\bwhile\b"),
            ("FOR", r"\bfor\b"),
            ("REQUIRE", r"\brequire\b"),
            ("ID", r"[A-Za-z_][A-Za-z0-9_]*"),  # Identifiers
            ("EQ", r"=="),  # Equality operator
            ("ASSIGN", r"="),  # Assignment operator
            ("NE", r"!="),  # Not equal operator
            ("LTE", r"<="),  # Less than or equal to
            ("GTE", r">="),  # Greater than or equal to
            ("LT", r"<"),  # Less than
            ("GT", r">"),  # Greater than
            ("INCREMENT", r"\+\+"),  # Increment operator (must come before PLUS)
            ("DECREMENT", r"--"),  # Decrement operator (must come before MINUS)
            ("PLUSEQUAL", r"\+="),  # Addition assignment
            ("MINUSEQUAL", r"-="),  # Subtraction assignment
            ("PLUS", r"\+"),  # Addition operator
            ("MINUS", r"-"),  # Subtraction operator
            ("MULTEQUAL", r"\*="),  # Multiply operator
            ("DIVEQUAL", r"/="),  # Divide operator
            ("MULT", r"\*"),  # Multiplication operator
            ("MOD", r"%"),  # Modulus operator
            ("LPAREN", r"\("),  # Left parenthesis
            ("RPAREN", r"\)"),  # Right parenthesis
            ("LBRACE", r"\{"),  # Left curly brace
            ("RBRACE", r"\}"),  # Right curly brace
            ("LSQUARE", r"\["),  # Left square bracket
            ("RSQUARE", r"\]"),  # Right square bracket
            ("SEMICOLON", r";"),  # Semicolon
            ("COMMA", r","),  # Comma
            ("DOT", r"\."),  # Dot
            ("AND", r"&&"),  # Logical AND
            ("OR", r"\|\|"),  # Logical OR
            ("NOT", r"!"),  # Logical NOT
            ("MLCOMMENT", r"/\*[^*]*\*+(?:[^/*][^*]*\*+)*/"),  # Multi-line comments
            ("COMMENT", r"//.*(?=\n)"),  # Single-line comments
            ("DIV", r"/"),  # Division operator
            ("NEWLINE", r"\n"),  # Line breaks
            ("SKIP", r"[ \t]+"),  # Skip over spaces and tabs
            ("MISMATCH", r"."),  # Any other character
        ]

        tok_regex = "|".join(f"(?P<{n}>{p})" for n, p in token_spec)
        get_tok = re.compile(tok_regex, re.MULTILINE).match
        pos = 0
        mo = get_tok(self.input)
        while mo:
            kind = mo.lastgroup
            val = mo.group()
            if kind == "MISMATCH":
                raise RuntimeError(f"Unexpected {val!r} at line {self.line_num}")
            if kind == "NEWLINE":
                self.line_num += 1
            elif kind not in ("SKIP", "COMMENT", "MLCOMMENT"):
                if kind == "STRING":
                    val = val[1:-1]  # Strip quotes
                self.tokens.append(Token(kind, val, self.line_num))
            pos = mo.end()
            mo = get_tok(self.input, pos)
        self.tokens.append(Token("EOF", "", self.line_num))
        return self.tokens

# CPSC323 Assignment 3
# Rat26F Intermediate Code Generator
# By Simone Bacani, Vibhor Bhargava, Aaron Yu

from assignment1 import lexer
import sys


### PRODUCTION RULES CODED AS RECURSIVE DESCENT PARSER FUNCTIONS ###

# As required, part of the implementation is from
# 'Assignment 3 Partial Solutions.docx'.
class SimplifiedRat26F_ICG:
    """Intermediate code generator for a simplified version of the Rat26F programming language. Implemented as a Recursive Descent Parser class."""
    # The address of the first instruction
    # We set this to 1 to match the assembly code format in Assignment3.pdf
    # and the gen_instr implementation from 'Assignment 3 Partial Solutions.docx'
    INSTRUCTION_FIRST_ADDRESS = 1
    
    def __init__(self, source):
        self.source = source
        self.pos = 0

        
        self.instr_address = SimplifiedRat26F_ICG.INSTRUCTION_FIRST_ADDRESS

        # Rat26F program instruction table.
        self.instr_table = []

        # Memory addresses start at 10000
        self.memory_address = 10000

        # Rat26F symbol table
        # 'dict()' means the symbol table should be a hash map.
        self.symbol_table = dict()

        # Rat26F jump stack
        self.jump_stack = []

        # So output printed to show parser processes can be saved to file
        self.process_output = []

        # Initialize the lexer so self.token contains the first token
        # of the source code and self.pos points to the position after it.
        # Parser functions consume tokens by calling self._lexer()
        # after successfully matching the current token.
        self.token = None
        self._lexer()

        # The most recently parsed qualifier.
        # For simplified Rat26F, this should either be
        # 'integer' or 'boolean'.
        self._qualifier = None

        # The most recently parsed relational operator
        self._relop = None

        # The left-hand-side of the assign statement that's currently being parsed.
        # If no assign statement is currently being parsed, this is set to None. 
        self._assign_lhs = None

    def parse(self):
        """Parses the source code that was used to create this Rat26F_RDP instance."""
        self.SimplifiedRat26F()

    def _back_patch(self, jump_addr):
        """Links the instruction at the top of the jump stack to jump_addr.
        This works by popping the instruction at the top of the jump stack,
        and then overriding the operand of the *popped* instruction to
        jump_addr (which should generally be the current instruction address).

        Arguments:
            jump_addr (int): The address of the instruction to jump to
        """
        addr = self._pop_jumpstack()
        self.instr_table[addr - SimplifiedRat26F_ICG.INSTRUCTION_FIRST_ADDRESS]['oprnd'] = jump_addr

    def _is_declared(self, id):
        """Checks if id (a Rat26F identifier) is already in the symbol table."""
        return id in self.symbol_table

    def _declare(self, id, type):
        """Inserts id (a Rat26F identifier) into the symbol table.
        If the identifier is already in the symbol table, a syntax error is thrown.

        Arguments:
            id (string): The name of the identifier.
            type (string): The identifier's data type.
        """
        if self._is_declared(id):
            raise SyntaxError(f"Identifier '{id}' is declared more than once.")
        
        self.symbol_table[id] = {
            'address': self.memory_address,
            'identifier': id,
            'type': type
        }

        self.memory_address += 1

    def _get_address(self, id):
        """Gets the address of id (a Rat26F identifier)."""
        return self.symbol_table[id]['address']

    def _gen_instr(self, op, oprnd):
        """Appends an instruction to the instruction table and updates the symbol table as needed.

        Arguments:
            op (string): The operation to append to the instruction table. Examples include ADD, SUB, MUL, DIV. See Assignment3.pdf for full list of instructions.
            oprnd (any, optional): The first argument to the instruction. For PUSHI, this is the integer that will be pushed on top of the program stack at runtime. For PUSHM, POPM, JUMPZ, and JUMP, this is a memory address. 
        """

        # self.instr_table[self.instr_address] = {
        #     'address': self.instr_address,
        #     'op': op,
        #     'oprnd': oprnd
        # }
        self.instr_table.append({
            'address': self.instr_address,
            'op': op,
            'oprnd': oprnd
        })

        self.instr_address += 1

    def _pop_jumpstack(self):
        """Removes and returns the instruction address at the top of the jumpstack"""
        return self.jump_stack.pop()

    def _push_jumpstack(self, addr):
        """Inserts an instruction address into the top of the jump stack"""
        self.jump_stack.append(addr)

    # Convenience function, mainly so the coding style matches the one from the assignment instructions
    # (where calls to lexer() made by the RDP functions do not supply parameters and expect the lexer function
    # to move to the next tokens for them)
    # For this to work here, make sure to call "self._lexer()" in the RDP functions instead of just "lexer()"
    # Note the _ at the beginning
    def _lexer(self):
        # This call to lexer() uses the lexer function from assignment1 (see assignment1.py for details)
        self.token, self.pos = lexer(self.source, self.pos)
        if self.token != None and self.token.token == "unknown":
            raise SyntaxError(f"{self._syntax_error_current_pos()} Unknown token '{self.token.lexeme}'")

    # Convienence function for getting the current token.
    # Note the _ at the beginning
    def _token(self):
        if self.token is None:
            return None
        return self.token.token

    # Convienence function for getting the current lexeme (token instance).
    # Note the _ at the beginning
    def _lexeme(self):
        if self.token is None:
            return None
        return self.token.lexeme

    # Adds processing output to process output list.
    def _add_parser_output(self, text):
        self.process_output.append(text)

    # Adds the current token and lexeme to processing output list for future printing.
    def _print_token_lexeme(self):
        self._add_parser_output(f"Token: {self._token():<16}Lexeme: {self._lexeme()}")

    # Returns a string that tells the user where the syntax error is.
    def _syntax_error_current_pos(self):
        return f"Syntax error while parsing source code at character #{self.pos}."

    # Raises a syntax error. Should be called when a syntax error is detected and you want formatted information about the syntax error.
    def _syntax_error(self, expected_token, additional_info=""):
        # TODO: Figure out how to get line numbers displayed in the error
        raise SyntaxError(f"{self._syntax_error_current_pos()}\n\tExpected token: {expected_token}\n\tGot this token instead: {self._token()}\n\tWith this lexeme: {self._lexeme()}\n{additional_info}")

    # Raises a syntax error that tells the user a semicolon is missing.
    def _syntax_error_missing_semicolon(self):
        # TODO: Figure out how to get line numbers displayed in the error
        raise SyntaxError(f"{self._syntax_error_current_pos()} Missing ';'")


    # Simplified R1. <Rat26F> ::= @ <Opt Declaration List> @ <Statement List>
    def SimplifiedRat26F(self):
        self._add_parser_output(
            "<Simplified Rat26F> ::= @ <Opt Declaration List> @ <Statement List>"
        )

        # Simplified Rat26F does not allow functions
        # self.OptFunctionDefinitions()
        if self._token() == 'keyword' and self._lexeme() == 'function':
            self._syntax_error('@', 'Simplified Rat26F does not allow functions.')

        # First @
        if self._token() == "separator" and self._lexeme() == "@":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error("@")

        # Optional declarations
        self.OptDeclarationList()

        # Second @
        if self._token() == "separator" and self._lexeme() == "@":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error("@")

        # Statement list
        # This has been commented out for now to test that declarations work as expected.
        self.StatementList()

    # R2. <Opt Function Definitions> ::= <Function Definitions>  |  <Empty>
    def OptFunctionDefinitions(self):
        self._add_parser_output("<Opt Function Definitions> ::= <Function Definitions>  |  <Empty>")
        if (self._token() == "keyword"
                and self._lexeme() == "function"):
            self.FunctionDefinitions()
        else:
            self.Empty()

    # R3. <Function Definitions> ::= <Function> | <Function> <Function Definitions>
    def FunctionDefinitions(self):
        self._add_parser_output("<Function Definitions> ::= <Function> | <Function> <Function Definitions>")
        self.Function()
        if (self._token() == "keyword"
                and self._lexeme() == "function"):
            self.FunctionDefinitions()

    # R4. <Function> ::= function <Identifier> ( <Opt Parameter List> ) <Opt Declaration List> <Body>
    def Function(self):
        self._add_parser_output("<Function> ::= function <Identifier> ( <Opt Parameter List> ) <Opt Declaration List> <Body>")
            # function keyword
        if self._token() == "keyword" and self._lexeme() == "function":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error("function")

        # identifier
        if self._token() == "identifier":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error("identifier", "Expected function name.")

        # (
        if self._token() == "separator" and self._lexeme() == "(":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error("(", "Expected '(' after function name.")

        # optional parameters
        self.OptParameterList()

        # )
        if self._token() == "separator" and self._lexeme() == ")":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error(")", "Expected ')' after parameter list.")

        # optional declarations
        self.OptDeclarationList()

        # body
        self.Body()

    # R5. <Opt Parameter List> ::= <Parameter List> | <Empty>
    def OptParameterList(self):
        self._add_parser_output("<Opt Parameter List> ::= <Parameter List> | <Empty>")
        if self._token() == "identifier":
            self.ParameterList()
        else:
            self.Empty()

    # R6. <Parameter List> ::= <Parameter> | <Parameter>, <Parameter List>
    def ParameterList(self):
        self._add_parser_output("<Parameter List> ::= <Parameter> | <Parameter>, <Parameter List>")
        self.Parameter()

        if self._token() == "separator" and self._lexeme() == ",":
            self._print_token_lexeme()
            self._lexer()
            self.ParameterList()

    # R7. <Parameter> ::= <IDs> <Qualifier> 
    def Parameter(self):
        self._add_parser_output("<Parameter> ::= <IDs> <Qualifier> ")
        self.IDs()
        self.Qualifier()

    # R8. <Qualifier> ::= integer | boolean | real
    # def Qualifier(self):
    #     self._add_parser_output("<Qualifier> ::= integer | boolean | real")

    #     if self._token() == "keyword" and self._lexeme() in ["integer", "boolean", "real"]:
    #         self._print_token_lexeme()
    #         self._lexer()
    #     else:
    #         self._syntax_error("keyword", "The provided keyword must be 'integer', 'boolean', or 'real'")

    # Simplified R8: <Qualifier> ::= integer | boolean
    # Integer and boolean only. No real.
    def Qualifier(self):
        self._add_parser_output("<Qualifier> ::= integer | boolean")
        if self._token() == "keyword" and self._lexeme() in ["integer", "boolean"]:
            self._print_token_lexeme()
            self._qualifier = self._lexeme()
            self._lexer()
        else:
            self._syntax_error("keyword", "The provided keyword must be 'integer' or 'boolean'")

    # R9. <Body> ::= {< Statement List >}
    def Body(self):
        self._add_parser_output("<Body> ::= {< Statement List >}")
        if self._token() == "separator" and self._lexeme() == "{":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error("separator", "Expected '{'")

        self.StatementList()

        if self._token() == "separator" and self._lexeme() == "}":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error("separator", "Expected '}'")

    # R10. <Opt Declaration List> ::= <Declaration List> | <Empty>
    def OptDeclarationList(self):
        self._add_parser_output("<Opt Declaration List> ::= <Declaration List> | <Empty>")
        if (self._token() == "keyword"):
            
            if self._lexeme() in ["integer", "boolean"]:
                self.DeclarationList()
            else:
                self._syntax_error("integer or boolean")
        else:
            self.Empty()

    # R11. <Declaration List>  := <Declaration> ;     |      <Declaration> ; <Declaration List>
    def DeclarationList(self):
        self._add_parser_output("<Declaration List>  := <Declaration> ;     |      <Declaration> ; <Declaration List>")
        self.Declaration()
        if self._token() == "separator" and self._lexeme() == ";":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error_missing_semicolon()

        if (self._token() == "keyword"
                and self._lexeme() in ["integer", "boolean"]):
            self.DeclarationList()

    # R12. <Declaration> ::=   <Qualifier> <IDs>
    def Declaration(self):
        self._add_parser_output(
            "<Declaration> ::= <Qualifier> <IDs>"
        )

        self.Qualifier()
        self.IDs(lambda id: self._declare(id, self._qualifier))

    # R13. <IDs> ::=     <Identifier>    | <Identifier>, <IDs>
    # Contains a parameter forEachId, which is a lambda function
    # that executes for each detected identifier
    def IDs(self, forEachId = None):
        self._add_parser_output(
            "<IDs> ::= <Identifier> | <Identifier>, <IDs>"
        )

        if self._token() == "identifier":
            self._print_token_lexeme()
            if forEachId: forEachId(self._lexeme())
            self._lexer()
        else:
            self._syntax_error("identifier")

        if self._token() == "separator" and self._lexeme() == ",":
            self._print_token_lexeme()
            self._lexer()
            self.IDs(forEachId)

    # R14. <Statement List> ::=   <Statement>   | <Statement> <Statement List>
    def StatementList(self):
        self._add_parser_output(
            "<Statement List> ::= <Statement> | "
            "<Statement> <Statement List>"
        )

        self.Statement()

        while (
                self._token() == "identifier"
                or (
                    self._token() == "separator"
                    and self._lexeme() == "{"
                )
                or (
                    self._token() == "keyword"
                    and self._lexeme() in [
                        "if",
                        "return",
                        "put",
                        "get",
                        "while"
                    ]
                )
            ):
                self.Statement()

    # R15. <Statement> ::= <Compound> | <Assign>
    #       | <If> | <Return> | <Print> | <Scan> | <While>
    def Statement(self):
        if self._token() == "separator" and self._lexeme() == "{":
            self._add_parser_output("<Statement> ::= <Compound>")
            self.Compound()

        elif self._token() == "identifier":
            self._add_parser_output("<Statement> ::= <Assign>")
            self.Assign()

        elif self._token() == "keyword" and self._lexeme() == "if":
            self._add_parser_output("<Statement> ::= <If>")
            self.If()

        elif self._token() == "keyword" and self._lexeme() == "return":
            self._add_parser_output("<Statement> ::= <Return>")
            self.Return()

        elif self._token() == "keyword" and self._lexeme() == "put":
            self._add_parser_output("<Statement> ::= <Print>")
            self._add_parser_output("<Print> ::= put ( <Expression> ) ;")

            # put
            self._print_token_lexeme()
            self._lexer()

            # (
            if self._token() == "separator" and self._lexeme() == "(":
                self._print_token_lexeme()
                self._lexer()
            else:
                self._syntax_error("(")

            # Expression
            self.Expression()

            self._gen_instr('STDOUT', None)

            # )
            if self._token() == "separator" and self._lexeme() == ")":
                self._print_token_lexeme()
                self._lexer()
            else:
                self._syntax_error(")")

            # ;
            if self._token() == "separator" and self._lexeme() == ";":
                self._print_token_lexeme()
                self._lexer()
            else:
                self._syntax_error_missing_semicolon()

        elif self._token() == "keyword" and self._lexeme() == "get":
            self._add_parser_output("<Statement> ::= <Scan>")
            self.Scan()

        elif self._token() == "keyword" and self._lexeme() == "while":
            self._add_parser_output("<Statement> ::= <While>")
            self.While()

        else:
            self._syntax_error("statement")

    # R16. <Compound> ::= { <Statement List> }
    def Compound(self):
        self._add_parser_output(
            "<Compound> ::= { <Statement List> }"
        )

        if self._token() == "separator" and self._lexeme() == "{":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error("{")

        self.StatementList()

        if self._token() == "separator" and self._lexeme() == "}":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error("}")

    # R17. <Assign> ::= <Identifier> = <Expression> ;
    def Assign(self):
        self._add_parser_output(
            "<Assign> ::= <Identifier> = <Expression> ;"
        )

        # Identifier
        save = None

        if self._token() == "identifier":
            self._print_token_lexeme()
            save = self._lexeme()

            if self._is_declared(save):
                self._assign_lhs = self.symbol_table[save]
            else:
                raise Exception(f"Attemped to assign symbol '{save}' without declaring it")

            self._lexer()
        else:
            self._syntax_error("identifier")

        # =
        if self._token() == "operator" and self._lexeme() == "=":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error("=", "Expected assignment operator.")

        # Expression
        self.Expression()
        self._gen_instr('POPM', self._get_address(save))

        # ;
        if self._token() == "separator" and self._lexeme() == ";":
            self._print_token_lexeme()
            self._assign_lhs = None

            self._lexer()
        else:
            self._syntax_error_missing_semicolon()

    # R18. <If> ::= if ( <Condition> ) <Statement> <If Prime>
    def If(self):
        self._add_parser_output(
            "<If> ::= if ( <Condition> ) <Statement> <If Prime>"
        )

        # consume if
        if self._token() == "keyword" and self._lexeme() == "if":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error("if")

        # (
        if self._token() == "separator" and self._lexeme() == "(":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error("(")

        # condition
        self.Condition()

        # )
        if self._token() == "separator" and self._lexeme() == ")":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error(")")

        # statement after condition
        self.Statement()
        self._back_patch(self.instr_address)

        # optional else/fi
        self.IfPrime()

    # Simplified R19. <If Prime> ::= endif | else <Statement> endif
    def IfPrime(self):
        if self._token() == "keyword" and self._lexeme() == "else":
            self._add_parser_output(
                "<If Prime> ::= else <Statement> fi"
            )

            # consume else
            self._print_token_lexeme()
            self._lexer()

            # statement after else
            self.Statement()

            # consume fi
            if self._token() == "keyword" and self._lexeme() == "fi":
                self._print_token_lexeme()
                self._lexer()
            else:
                self._syntax_error("fi")

        elif self._token() == "keyword" and self._lexeme() == "fi":
            self._add_parser_output(
                "<If Prime> ::= fi"
            )

            # consume fi
            self._print_token_lexeme()
            self._lexer()

        else:
            self._syntax_error("fi or else")

    # R20. <Return> ::= return ; | return <Expression> ;
    def Return(self):
        self._add_parser_output(
            "<Return> ::= return ; | return <Expression> ;"
        )

        # return
        if self._token() == "keyword" and self._lexeme() == "return":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error("return")

        # empty return: return ;
        if self._token() == "separator" and self._lexeme() == ";":
            self._print_token_lexeme()
            self._lexer()
            return

        # return expression;
        self.Expression()

        if self._token() == "separator" and self._lexeme() == ";":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error_missing_semicolon()

    # R21 helper function: Generates the instructions for each scanned ID in a get() call.
    # Necessary because a Python lambda function cannot have multiple expressions
    def Scan_forEachId(self, id):
        if (self._is_declared(id) == False):
            raise Exception(f"Attempted to use symbol '{id}' without declaring it.")

        self._gen_instr('STDIN', None)
        self._gen_instr('POPM', self._get_address(id))

    # R21. <Scan> ::= get ( <IDs> );
    def Scan(self):
        self._add_parser_output("<Scan> ::= get ( <IDs> );")

        # get
        if self._token() == "keyword" and self._lexeme() == "get":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error("get")

        # (
        if self._token() == "separator" and self._lexeme() == "(":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error("(")

        # IDs
        self.IDs(lambda id: self.Scan_forEachId(id))

        if self._token() == "separator" and self._lexeme() == ")":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error(")")

        # ;
        if self._token() == "separator" and self._lexeme() == ";":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error_missing_semicolon()


    # R22. <While> ::= while ( <Condition> ) <Statement>
    def While(self):
        self._add_parser_output(
            "<While> ::= while ( <Condition> ) <Statement>"
        )

        addr = self.instr_address
        self._gen_instr('LABEL', None)

        # consume while
        if self._token() == "keyword" and self._lexeme() == "while":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error("while")

        # (
        if self._token() == "separator" and self._lexeme() == "(":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error("(")

        # condition
        self.Condition()

        # )
        if self._token() == "separator" and self._lexeme() == ")":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error(")")

        # statement body
        self.Statement()
        self._gen_instr('JUMP', addr)
        self._back_patch(self.instr_address)

   # R23. <Condition> ::= <Expression> <Relop> <Expression>
    def Condition(self):
        self._add_parser_output("<Condition> ::= <Expression> <Relop> <Expression>")
        self.Expression()
        self.Relop()
        self.Expression()

        RELOP_TO_INST = {
            '==': 'EQU',
            '!=': 'NEQ',
            '>': 'GRT',
            '<': 'LES',
            '<=': 'LEQ',
            '>=': 'GEQ'
        }

        self._gen_instr(RELOP_TO_INST[str(self._relop)], None)
        self._push_jumpstack(self.instr_address)
        self._gen_instr('JUMPZ', None)

   # R24. <Relop> ::= == | != | > | < | <= | >=
    def Relop(self):
        self._add_parser_output("<Relop> ::= == | != | > | < | <= | >=")
        if self._token() == "operator" and self._lexeme() in [
            "==", "!=", ">", "<", "<=", ">="
        ]:
            self._print_token_lexeme()
            self._relop = self._lexeme()

            self._lexer()
        else:
            self._syntax_error("relational operator")

   # R25. <Expression> ::= <Expression> + <Term> | <Expression> - <Term> | <Term>
    def Expression(self):
        self._add_parser_output("<Expression> ::= <Expression> + <Term> | <Expression> - <Term> | <Term>")
        self.Term()
        self.ExpressionPrime()

    # R25a (Expression'): +, -, and expression chains
    def ExpressionPrime(self):
        if self._token() == "operator": # and self._lexeme() in ["+", "-"]:
            match (self._lexeme()):
                case '+':
                    self._print_token_lexeme()
                    self._lexer()
                    self.Term()
                    self._gen_instr('ADD', None)
                    self.ExpressionPrime()
                case '-':
                    self._print_token_lexeme()
                    self._lexer()
                    self.Term()
                    self._gen_instr('SUB', None)
                    self.ExpressionPrime()

   # R26. <Term> ::= <Term> * <Factor> | <Term> / <Factor> | <Factor>
    def Term(self):
        self._add_parser_output("<Term> ::= <Term> * <Factor> | <Term> / <Factor> | <Factor>")
        self.Factor()
        self.TermPrime()

    # R26a (Term'): *, /, and term chains
    def TermPrime(self):
        if self._token() == "operator" and self._lexeme() in ["*", "/"]:
            match (self._lexeme()):
                case '*':
                    self._print_token_lexeme()
                    self._lexer()
                    self.Factor()
                    self._gen_instr('MUL', None)
                    self.TermPrime()
                case '/':
                    self._print_token_lexeme()
                    self._lexer()
                    self.Factor()
                    self._gen_instr('DIV', None)
                    self.TermPrime()
    
   # R27. <Factor> ::= - <Primary> | <Primary>
    def Factor(self):
        self._add_parser_output("<Factor> ::= - <Primary> | <Primary>")
        if self._token() == "operator" and self._lexeme() == "-":
            self._print_token_lexeme()

            # Multiply by -1
            self._gen_instr('PUSHI', -1)
            self._gen_instr('MUL', None)

            self._lexer()
            self.Primary()
        else:
            self.Primary()

   # R28. <Primary> ::= <Identifier> | <Integer> | <Identifier> ( <IDs> ) | ( <Expression> ) |
    def Primary(self):
        self._add_parser_output(
            "<Primary> ::= <Identifier> | <Integer> | "
            "<Identifier> ( <IDs> ) | ( <Expression> ) | "
            "<Real> | true | false"
        )

        # Identifier or function call
        if self._token() == "identifier":
            self._print_token_lexeme()

            id_name = self._lexeme()
            if (not self._is_declared(id_name)):
                raise Exception(f"Attempted to use symbol '{id_name}' without declaring it.")

            id_symbol = self.symbol_table[id_name]
            if (self._assign_lhs != None and self._assign_lhs['type'] != id_symbol['type']):
                raise Exception(f"Assign statement: LHS type '{self._assign_lhs['type']}' and RHS type '{id_symbol['type']}' does not match.")

            self._gen_instr('PUSHM', self._get_address(self._lexeme()))
            self._lexer()

            # <Identifier> ( <IDs> )
            if self._token() == "separator" and self._lexeme() == "(":
                self._print_token_lexeme()
                self._lexer()

                # Optional IDs (allows empty function calls like foo())
                if not (self._token() == "separator" and self._lexeme() == ")"):
                    self.IDs()

                if self._token() == "separator" and self._lexeme() == ")":
                    self._print_token_lexeme()
                    self._lexer()
                else:
                    self._syntax_error(")")

        # Integer
        elif self._token() == "integer":
            self._print_token_lexeme()

            if (self._assign_lhs != None and self._assign_lhs['type'] != 'integer'):
                raise Exception(f"Assign statement: LHS type '{self._assign_lhs['type']}' and RHS type 'integer' does not match.")            

            self._gen_instr('PUSHI', self._lexeme())
            self._lexer()

        # Real
        elif self._token() == "real":
            # self.Real()
            raise SyntaxError('Simplified Rat26F does not allow real values.')

        # ( <Expression> )
        elif self._token() == "separator" and self._lexeme() == "(":
            self._print_token_lexeme()
            self._lexer()

            self.Expression()

            if self._token() == "separator" and self._lexeme() == ")":
                self._print_token_lexeme()
                self._lexer()
            else:
                self._syntax_error(")")

        # true | false
        elif self._token() == "keyword" and self._lexeme() in ["true", "false"]:
            self._print_token_lexeme()

            if (self._assign_lhs != None and self._assign_lhs['type'] != 'boolean'):
                raise Exception(f"Assign statement: LHS type '{self._assign_lhs['type']}' and RHS type 'boolean' does not match.")            

            # true = 1, false = 0
            self._gen_instr('PUSHI', 1 if self._lexeme() == 'true' else 0)

            self._lexer()
        else:
            self._syntax_error(
                "identifier, integer, true, false, or '('"
            )
   # <Real> | true | false
    def Real(self):
        self._add_parser_output("<Real> ::= <Real>")

        if self._token() == "real":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error("real")

   # R29. <Empty> ::= eps
    def Empty(self):
        self._add_parser_output("<Empty> ::= eps")
        # Nothing to do here, as this is an empty production


###########################################################


def main():
    if len(sys.argv) < 2 or len(sys.argv) > 3:
        print("Usage: assignment3.py [input file] [output file (optional)]")
        sys.exit(1)

    out_name = sys.argv[2] if len(sys.argv) == 3 else "output.txt"

    # Read the whole file at once, since comments can span several lines
    with open(sys.argv[1]) as f:
        source = f.read()

    parser = SimplifiedRat26F_ICG(source)

    parser_error = None
    try:
        parser.parse()
    except Exception as e:
        parser_error = e

    output = ""
    print(f'GENERATED ASSEMBLY CODE\n{27 * '-'}\n')
    for i in range(len(parser.instr_table)):
        inst = parser.instr_table[i]
        inst_string = f'{inst['address']} {inst['op']}'
        
        oprnd = inst['oprnd']
        if oprnd != None:
            inst_string += f' {str(oprnd)}'

        if i < (len(parser.instr_table) - 1): inst_string += '\n'
        
        output += inst_string

    if parser_error:
        output = output + '\nERROR: ' + str(parser_error)
    
    print(output)
    print(2 * '\n')

    # TODO: Figure out how to save the symbol table. Should the symbol table be saved as a separate file?
    symbol_table_output = (
        f"SYMBOL TABLE\nIdentifier{4*' '}MemoryLocation{4*' '}Type"
        + f'\n{10 * '-'}{4 * ' '}{14 * '-'}{4 * ' '}{8 * '-'}\n'
    )
    for id in parser.symbol_table:
        symbol = parser.symbol_table[id]
        symbol_table_output += f'{symbol['identifier']:<14}{symbol['address']:<18}{symbol['type']}\n'

    print(symbol_table_output)

    with open(out_name, "w") as out:
        out.write(output + "\n")

    if parser_error:
        print('A parsing error occurred. Source code that was parsed just before the error:')
        print(f"{'\n'.join(parser.process_output)}\n")
        raise parser_error

if __name__ == "__main__":
    main()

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
    def __init__(self, source):
        self.source = source
        self.pos = 0

        # First instruction has address 0
        # We define this way to match the gen_instr implementation from
        # 'Assignment 3 Partial Solutions.docx'
        self.instr_address = 0

        # Rat26F program instruction table.
        self.instr_table = []

        # Memory addresses start at 10000
        self.memory_address = 10000

        # Rat26F symbol table
        # 'dict()' means the symbol table should be a hash map.
        self.symbol_table = dict()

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

    def parse(self):
        """Parses the source code that was used to create this Rat26F_RDP instance."""
        self.SimplifiedRat26F()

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


    # R1. <Rat26F> ::= <Opt Function Definitions> @ <Opt Declaration List> @ <Statement List>
    def SimplifiedRat26F(self):
        self._add_parser_output(
            "<Rat26F> ::= <Opt Function Definitions> @ <Opt Declaration List> @ <Statement List>"
        )

        # Simplified Rat26F has no functions
        # self.OptFunctionDefinitions()

        # First @
        if self._token() == "separator" and self._lexeme() == "@":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error("@")

        # Optional declarations
        # self.Simplified_OptDeclarationList()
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
        # self.Simplified_StatementList()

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

    # Simplified R8: <Qualifier> ::= integer | boolean | real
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

    # Simplified R10: Opt Declaration List
    # def OptDeclarationList(self):
    #     if (self._token() == "keyword"):
    #         if self._lexeme() in ['integer', 'boolean']:
    #             # self.Simplified_DeclarationList()
    #             self.DeclarationList()
    #     else:
    #         self.Empty()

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

    # Simplified R11: Declaration List
    def Simplified_DeclarationList(self):
        self._add_parser_output("<Declaration List>  := <Declaration> ;     |      <Declaration> ; <Declaration List>")
        self.Simplified_Declaration()
        if self._token() == "separator" and self._lexeme() == ";":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error_missing_semicolon()

        if (self._token() == "keyword"
                and self._lexeme() in ["integer", "boolean"]):
            self.Simplified_DeclarationList()

    # R12. <Declaration> ::=   <Qualifier> <IDs>
    def Declaration(self):
        self._add_parser_output(
            "<Declaration> ::= <Qualifier> <IDs>"
        )

        self.Qualifier()
        self.IDs(lambda id: self._declare(id, self._qualifier))

    # Simplified R12: Declaration
    # For consistency, we define this separately from the original Declaration() RDP function.
    def Simplified_Declaration(self):
        self._add_parser_output(
            "<Declaration> ::= <Qualifier> <IDs>"
        )
        
        self.Simplified_Qualifier()
        self.Simplified_IDs()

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

    # Simplified R13. <IDs> ::=     <Identifier>    | <Identifier>, <IDs>
    def Simplified_IDs(self):
        self._add_parser_output(
            "<IDs> ::= <Identifier> | <Identifier>, <IDs>"
        )

        if self._token() == "identifier":
            self._print_token_lexeme()
            self._declare(self._lexeme(), self._qualifier)
            self._lexer()
        else:
            self._syntax_error("identifier")

        if self._token() == "separator" and self._lexeme() == ",":
            self._print_token_lexeme()
            self._lexer()
            self.Simplified_IDs()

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

    # Simplified R14: Statement List
    def Simplified_StatementList(self):
        self._add_parser_output(
            "<Statement List> ::= <Statement> | "
            "<Statement> <Statement List>"
        )
        self.Simplified_Statement()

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

    def Simplified_Statement(self):
        if self._token() == "separator" and self._lexeme() == "{":
            self._add_parser_output("<Statement> ::= <Compound>")
            self.Simplified_Compound()

        elif self._token() == "identifier":
            self._add_parser_output("<Statement> ::= <Assign>")
            self.Simplified_Assign()

        elif self._token() == "keyword" and self._lexeme() == "if":
            self._add_parser_output("<Statement> ::= <If>")
            self.Simplified_If()

        elif self._token() == "keyword" and self._lexeme() == "return":
            self._add_parser_output("<Statement> ::= <Return>")
            self.Simplified_Return()

        elif self._token() == "keyword" and self._lexeme() == "put":
            self._add_parser_output("<Statement> ::= <Print>")
            self._add_parser_output("<Print> ::= put ( <Expression> ) ;")
            
            # put
            self._lexer()

            # (
            if self._token() == "separator" and self._lexeme() == "(":
                self._print_token_lexeme()
                self._lexer()
            else:
                self._syntax_error("(")

            # Expression
            self.Simplified_Expression()

            # )
            if self._token() == "separator" and self._lexeme() == ")":
                self._print_token_lexeme()
                self._lexer()
            else:
                self._syntax_error(")")

            # ;
            if self._token() == "separator" and self._lexeme() == ";":
                self._lexer()
            else:
                self._syntax_error_missing_semicolon()

        elif self._token() == "keyword" and self._lexeme() == "get":
            self._add_parser_output("<Statement> ::= <Scan>")
            self.Simplified_Scan()

        elif self._token() == "keyword" and self._lexeme() == "while":
            self._add_parser_output("<Statement> ::= <While>")
            self.Simplified_While()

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

    # Simplified R16. <Compound> ::= { <Statement List> }
    def Simplified_Compound(self):
        if self._token() == "separator" and self._lexeme() == "{":
            self._lexer()
        else:
            self._syntax_error("{")

        self.Simplified_StatementList()

        if self._token() == "separator" and self._lexeme() == "}":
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
            self._lexer()
        else:
            self._syntax_error_missing_semicolon()

    # Simplified R17: Assign
    def Simplified_Assign(self):
        if self._token() == 'identifier':
            save = self._lexeme()
            self._print_token_lexeme()
            self._lexer()
            if self._token() == 'operator' and self._lexeme() == '=':
                self._print_token_lexeme()
                self._lexer()
                # self.Simplified_Expression()
                self.Expression()
                self._gen_instr('POPM', self._get_address(save))
            else:
                self._syntax_error('=', '= expected')
        else:
            self._syntax_error('identifier', 'id expected')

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

        # optional else/fi
        self.IfPrime()

    # Simplified R18. <If> ::= if ( <Condition> ) <Statement> <If Prime>
    def Simplified_If(self):
        # consume if
        if self._token() == "keyword" and self._lexeme() == "if":
            self._lexer()
        else:
            self._syntax_error("if")

        # (
        if self._token() == "separator" and self._lexeme() == "(":
            self._lexer()
        else:
            self._syntax_error("(")

        # condition
        self.Simplified_Condition()

        # )
        if self._token() == "separator" and self._lexeme() == ")":
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error(")")

        # statement after condition
        self.Simplified_Statement()
        self._back_patch(self.instr_address)

        # optional else/fi
        self.Simplified_IfPrime()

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

    # R19. <If Prime> ::= endif | else <Statement> endif
    def Simplified_IfPrime(self):
        if self._token() == "keyword" and self._lexeme() == "else":
            self._add_parser_output(
                "<If Prime> ::= else <Statement> fi"
            )

            # consume else
            self._print_token_lexeme()
            self._lexer()

            # statement after else
            self.Simplified_Statement()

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
        self.IDs(lambda _: self._gen_instr('STDIN', None))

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

    # R21. <Scan> ::= get ( <IDs> );
    def Simplified_Scan(self):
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
        # How to extract all of the IDs?? Figure this out.
        self.IDs()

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


    # R22. <While> ::= while ( <Condition> ) <Statement>
    def While(self):
        self._add_parser_output(
            "<While> ::= while ( <Condition> ) <Statement>"
        )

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

    # Simplified R22: While
    def Simplified_While(self):
        if self._token() == 'while':
            addr = self.instr_address
            self._gen_instr('LABEL', None)
            self._lexer()
            if self._token() == 'separator' and self._lexeme() == '(':
                self._lexer()
                self.Simplified_Condition()
                if self._token() == 'separator' and self._lexeme() == ')':
                    self._lexer()
                    self.Simplified_Statement()
                    self._gen_instr('JUMP', addr)
                    self._back_patch(addr) # ???
                    self._lexer()
                else:
                    self._syntax_error(')')
            else:
                self._syntax_error('(')
        else:
            self._syntax_error('while')


   # R23. <Condition> ::= <Expression> <Relop> <Expression>
    def Condition(self):
       self._add_parser_output("<Condition> ::= <Expression> <Relop> <Expression>")
       self.Expression()
       self.Relop()
       self.Expression()

    # Simplified R23. <Condition> ::= <Expression> <Relop> <Expression>
    def Simplified_Condition(self):
        self.Simplified_Expression()
        self.Simplified_Relop()
        self.Simplified_Expression()

   # R24. <Relop> ::= == | != | > | < | <= | >=
    def Relop(self):
        self._add_parser_output("<Relop> ::= == | != | > | < | <= | >=")
        if self._token() == "operator" and self._lexeme() in [
            "==", "!=", ">", "<", "<=", ">="
        ]:
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error("relational operator")

    # Simplified R24. <Relop> ::= == | != | > | < | <= | >=
    def Simplified_Relop(self):
        # if self._token() == "operator" and self._lexeme() in [
        #     "==", "!=", ">", "<", "<=", ">="
        # ]:
        #     self._print_token_lexeme()
        #     self._lexer()
        # else:
        #     self._syntax_error("relational operator")
        if self._token() != 'operator':
            self._syntax_error('relational operator')
            return

        # Relational operators mapped to instructions
        RELOP_TO_INST = {
            '==': 'EQU',
            '!=': 'NEQ',
            '>': 'GRT',
            '<': 'LES',
            '<=': 'LEQ',
            '>=': 'GEQ'
        }

        self._gen_instr(RELOP_TO_INST[ self._lexeme() ], None)
        self._push_jumpstack(self.instr_address)
        self._gen_instr('JUMPZ', None)
        
        # match ( self._lexeme() ):
        #     case '==':
        #         self._gen_instr('LES', None)
        #         self._push_jumpstack(self.instr_address)
        #         self._gen_instr('JUMPZ', None)
        #     case '!=':
        #         self._gen_instr('NEQ', None)
        #         self._push_jumpstack(self.instr_address)
        #         self._gen_instr('JUMPZ', None)
        #     case ''

   # R25. <Expression> ::= <Expression> + <Term> | <Expression> - <Term> | <Term>
    def Expression(self):
        self._add_parser_output("<Expression> ::= <Expression> + <Term> | <Expression> - <Term> | <Term>")
        self.Term()

        if self._token() == "operator": # and self._lexeme() in ["+", "-"]:
            self._print_token_lexeme()
            can_continue = False
            match (self._lexeme()):
                case '+':
                    can_continue = True
                    self._gen_instr('ADD', None)
                case '-':
                    can_continue = True
                    self._gen_instr('SUB', None)

            if can_continue:
                self._lexer()
                self.Expression()

    # Simplified R25: Expression
    # def Simplified_Expression(self):
    #     self._add_parser_output('Simplified_Expression')
    #     self.Simplified_Expression_T()
    #     self.Simplified_Expression_EPrime()

    # Simplified R25a
    def Simplified_Expression_EPrime(self):
        self._add_parser_output("Simplified_Expression_E'")
        if self._token() == 'operator' and self._lexeme() == '+':
            self._print_token_lexeme()
            self._lexer()
            self.Simplified_Expression_T()
            self._gen_instr('ADD', None)
            self.Simplified_Expression_EPrime()

    # Simplified R25b
    def Simplified_Expression_T(self):
        self._add_parser_output('Simplified_Expression_T')
        self.Simplified_Expression_F()
        self.Simplified_Expression_TPrime()

    # Simplified R25c
    def Simplified_Expression_TPrime(self):
        self._add_parser_output("Simplified_Expression_T'")
        if self._token() == 'operator' and self._lexeme() == '*':
            self._print_token_lexeme()
            self._lexer()
            self.Simplified_Expression_F()
            self._gen_instr('MUL', None)
            self.Simplified_Expression_TPrime()

    # Simplified R25d
    def Simplified_Expression_F(self):
        self._add_parser_output("Simplified_Expression_F")
        if self._token() == 'identifier':
            self._gen_instr('PUSHM', self._get_address(self._lexeme()))
            self._print_token_lexeme()
            self._lexer()
        else:
            self._syntax_error('id')

   # R26. <Term> ::= <Term> * <Factor> | <Term> / <Factor> | <Factor>
    def Term(self):
        self._add_parser_output("<Term> ::= <Term> * <Factor> | <Term> / <Factor> | <Factor>")
        self.Factor()
        if self._token() == "operator" and self._lexeme() in ["*", "/"]:
            self._print_token_lexeme()
            self._lexer()
            self.Term()
    
   # R27. <Factor> ::= - <Primary> | <Primary>
    def Factor(self):
        self._add_parser_output("<Factor> ::= - <Primary> | <Primary>")
        if self._token() == "operator" and self._lexeme() == "-":
            self._print_token_lexeme()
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
            self._lexer()

        else:
            self._syntax_error(
                "identifier, integer, real, true, false, or '('"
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
        inst_string = f'{inst['address'] + 1} {inst['op']}'
        
        oprnd = inst['oprnd']
        if oprnd != None:
            inst_string += f' {str(oprnd)}'

        if i < (len(parser.instr_table) - 1): inst_string += '\n'
        
        output += inst_string

    if parser_error:
        output = output + str(parser_error) + '\n'
    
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
        print('A parser error occurred. Source code that was parsed just before the error:')
        for line in parser.process_output:
            print(line)
            print('\n')
        raise parser_error

if __name__ == "__main__":
    main()

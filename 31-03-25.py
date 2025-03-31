# tokens : id, =, print, * / + -, (, ), numbers

from compilerlabs import Tokenizer, TokenizerError, TokenAction, ASTNode

class ParseError(Exception):
    pass

class RunError(Exception):
    pass

# class of recursive descent parser
class MyParser():

    def __init__(self,scanner):
        self.scanner = scanner
        self.next_symbol = next(self.scanner)
        self.symbol_table = {}

    def perror(self, expected):
        raise ParseError(f'Syntax perror at line {self.next_symbol.lineno} char {self.next_symbol.charpos}: Expected {expected}, found {self.next_symbol.token} instead')

    def rerror(self, message):
        raise RunError(f'Run-time error at line {self.next_symbol.lineno} char {self.next_symbol.charpos}: {message}')

    def match(self,expected):
        if self.next_symbol.token == expected:
            if self.next_symbol.token is not None:
                self.next_symbol = next(self.scanner)
        else:
            self.perror(expected)
            
    def parse(self):
        self.Stmt_list()
        self.match(None)
        print("Parsing successful")

    def Stmt_list(self): # EDW
        if self.next_symbol.token == 'ID' or self.next_symbol.token == 'print':
            self.Stmt()
            self.Stmt_list()
        elif self.next_symbol.token is None:
            return
        else:
            self.perror('ID or print')
    
    def Stmt(self):
        if self.next_symbol.token == 'ID':
            name = self.next_symbol.lexeme

            self.match('ID')
            self.match('=')

            f = self.Expr()

            self.symbol_table[name] = f

        elif self.next_symbol.token == 'print':
            self.match('print')
            print(self.Expr())
        else:
            self.perror('ID or print')

    def Factor(self):
        if self.next_symbol.token == '(':
            self.match('(')
            r = self.Expr()
            self.match(')')

            return r
        
        elif self.next_symbol.token == 'ID':
            name = self.next_symbol.lexeme
            position = f"at line: {self.next_symbol.lineno} and character position: {self.next_symbol.charpos}"
            self.match('ID')

            if name in self.symbol_table:
                return ASTNode(attributes={'type': 'DEREF', 'name': name, 'position': position})
            else:
                self.rerror(f'Undefined variable {name}')
        
        elif self.next_symbol.token == 'NUMBER':
            num = float(self.next_symbol.lexeme)
            self.match('NUMBER')
            return ASTNode(attributes={'type': 'NUMBER', 'value': num})
        else:
            self.perror('ATOM (, ID or NUMBER')

    def Addop(self):
        if self.next_symbol.token == '+':
            self.match('+')
            return '+'
        elif self.next_symbol.token == '-':
            self.match('-')
            return '-'
        else:
            self.perror('+ or -')

    def Mulop(self):
        if self.next_symbol.token == '*':
            self.match('*')
            return '*'
        elif self.next_symbol.token == '/':
            self.match('/')
            return '/'
        elif self.next_symbol.token == '%':
            self.match('%')
            return '%'
        else:
            self.perror('* or /')

    def Expr(self):
        if self.next_symbol.token in ["(", "ID", "NUMBER", "+", "-"]:
            f = self.Term()

            while self.next_symbol.token in ["+", "-"]:
                op = self.Addop()
                f2 = self.Term()

                if op == "+":
                    f += f2
                elif op == "-":
                    f -= f2

            return f
        else:
            self.perror('EXPR (, ID or NUMBER')

    def Term(self):
        if self.next_symbol.token in ['(', 'ID', 'NUMBER', "+", "-"]:
            f = self.Factor()

            while self.next_symbol.token in ["*", "/", "%"]:
                op = self.Mulop()
                f2 = self.Factor()

                if op == "*":
                    f *= f2
                elif op == "/":
                    f /= f2
                elif op == "%":
                    f %= f2

            return f
        else:
            self.perror('TERM (, ID or NUMBER')

t = Tokenizer()

t.pattern("[0-9]+([.][0-9]+)?", "NUMBER")
t.pattern("[a-zA-Z_][a-zA-Z0-9_]*", "ID", keywords=["print"])
# t.pattern(r"\*\*", "POWER")
t.pattern("[-+*/%()=]", TokenAction.TEXT)

t.pattern(r'\s+', TokenAction.IGNORE)
t.pattern('.',TokenAction.ERROR)

text = """
a = 2 + 7.55*44
print a
b = 3*(a-99.01)
print b*0.23
c = 5-3-2
print c
d = 8/4/2
print d
e = 10%4
print e
"""

scanner = t.scan(text)

parser = MyParser(scanner)

try:
    parser.parse()

    # print(parser.symbol_table)
except (TokenizerError, ParseError, RunError) as e:
    print(e)
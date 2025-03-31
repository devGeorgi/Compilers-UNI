# tokens : id, =, print, * / + -, (, ), numbers

from compilerlabs import Tokenizer, TokenizerError, TokenAction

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
            e = self.Expr()
            self.symbol_table[name] = e
        elif self.next_symbol.token == 'print':
            self.match('print')
            e = self.Expr()
            print(e)
        else:
            self.perror('ID or print')

    def Atom(self):
        if self.next_symbol.token == '(':
            self.match('(')
            e = self.Expr()
            self.match(')')
            return e
        
        elif self.next_symbol.token == 'ID':
            name = self.next_symbol.lexeme
            self.match('ID')
            if name in self.symbol_table:
                return self.symbol_table[name]
            else:
                self.rerror(f'Undefined variable {name}')

        elif self.next_symbol.token == 'NUMBER':
            num = float(self.next_symbol.lexeme)
            self.match('NUMBER')
            return num
        
        else:
            self.perror('(, ID or NUMBER')

    def Factor(self):
        if self.next_symbol.token in ['(', 'ID', 'NUMBER']:
            a = self.Atom()
            at = self.Atom_tail()
            if at is None:
                return a
            else:
                try:
                    result = float(a**at)
                except:
                    raise RunError("Error in Factor")
                return result
        elif self.next_symbol.token in ['+', '-']:
            op = self.Addop()
            f = self.Factor()
            if op == '-':
                return -f
            else:
                return f
        else:
            self.perror('(, ID, NUMBER, + or -')

    def Atom_tail(self):
        if self.next_symbol.token == '**':
            self.match('**')
            f = self.Factor()
            return f
        elif self.next_symbol.token in ['+', '-', '*', '/', '%', 'ID', 'print', ')', None]:
            return
        else:
            self.perror('**')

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

    def Term_tail(self): # EDW
        if self.next_symbol.token in ['+', '-']:
            op = self.Addop()
            f = self.Term()
            ft = self.Term_tail()

            if ft is None:
                return op, f
            if ft[0] == '+':
                return op, f + ft[1]
            else:
                return op, f - ft[1]
        elif self.next_symbol.token in ["ID", "print", ")", None]:
            return
        else:
            self.perror('+ or -')

    def Factor_tail(self): # EDW
        if self.next_symbol.token in ['*', '/']:
            op = self.Mulop()
            f = self.Factor()
            ft = self.Factor_tail()

            if ft is None:
                return op, f
            if ft[0] == '*':
                return op, f * ft[1]
            else:
                return op, f / ft[1]
            
        elif self.next_symbol.token in ["+", "-", "ID", "print", ")", None]:
            return 
        else:
            self.perror('* or /')


    def Expr(self):
        if self.next_symbol.token in ["(", "ID", "NUMBER", "+", "-"]:
            f = self.Term()

            while self.next_symbol.token in ["+", "-"]:
                op = self.Addop()
                fn = self.Term()

                if op == '+':
                    f += fn
                else:
                    f -= fn

            return f
        else :
            self.perror('(, ID, NUMBER, + or -')

    def Term(self):

        if self.next_symbol.token in ['(', 'ID', 'NUMBER', '+', '-']:
            f = self.Factor()

            while self.next_symbol.token in ['*', '/', '%']:
                op = self.Mulop()
                fn = self.Factor()

                if op == '*':
                    f *= fn
                elif op == '/':
                    f /= fn
                else :
                    f %= fn    

            return f
        else:
            self.perror('(, ID, NUMBER, +, -, *, / or %')

t = Tokenizer()

t.pattern("[0-9]+([.][0-9]+)?", "NUMBER")
t.pattern("[a-zA-Z_][a-zA-Z0-9_]*", "ID", keywords=["print"])
t.pattern(r'\*\*', "**")
t.pattern("[-+*/()=%]", TokenAction.TEXT)
t.pattern(r'\s+', TokenAction.IGNORE)
t.pattern('.',TokenAction.ERROR)

# text = """a = 2 + 7.55*44
# print a
# b = 3*(a-99.01)
# print b*0.23
# c = 5-3-2
# print c
# print 35 % 6 % 2
# print -(+27.32/-3.5/---8.0)
# print -4**3**-2
# """
text = """
print 35 % 6 % 2
print -(+27.32/-3.5/---8.0)
print -4**3**-2
"""

scanner = t.scan(text)

parser = MyParser(scanner)

try:
    parser.parse()
except (TokenizerError, ParseError, RunError) as e:
    print(e)
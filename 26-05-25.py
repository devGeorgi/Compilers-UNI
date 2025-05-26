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
        self.function_table = {}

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
        self.Program()
        self.match(None)
        return self.function_table
    
    def Program(self):
        if self.next_symbol.token in ["function", "id", "print", "if", "while", "return", None]:
            self.F_declarations()
            sl = self.Stmt_list()
            self.function_table[""] = ([], sl)
        else:
            self.perror('function, id, print, if, while, return or None')
    
    def F_declarations(self):
        if self.next_symbol.token == "function":
            self.F_declaration()
            self.F_declarations()
        elif self.next_symbol.token in ["id", "print", "if", "while", "return", None]:
            return
        else:
            self.perror('function, id, print, if, while, return or None')

    def F_declaration(self):
        if self.next_symbol.token == "function":
            self.match("function")
            funcname = self.next_symbol.lexeme
            self.match("id")
            self.match("(")
            pl = self.Param_list()
            self.match(")")
            bs = self.Block_stmt()
            self.function_table[funcname] = (pl, bs.subnodes)
        else:
            self.perror('function, id, print, if, while, return or None')

    def Param_list(self):
        if self.next_symbol.token == "id":
            param = self.next_symbol.lexeme
            self.match("id")
            pt = self.Param_tail()
            return [param] + pt
        elif self.next_symbol.token in [")"]:
            return []
        else:
            self.perror('id or )')
    
    def Param_tail(self):
        if self.next_symbol.token == ",":
            param = self.next_symbol.lexeme
            self.match(",")
            self.match("id")
            pt = self.Param_tail()
            return [param] + pt
        elif self.next_symbol.token in [")"]:
            return []
        else:
            self.perror(', or )')

    def Stmt_list(self): 
        if self.next_symbol.token in ["id", "print", "if", "while", "return"]:
            s = self.Stmt()
            se = self.Stmt_list()
            return [s] + se
        elif self.next_symbol.token is None or self.next_symbol.token == '}':
            return []
        else:
            self.perror('id or print')
    
    def Stmt(self):
        if self.next_symbol.token == 'id':
            name = self.next_symbol.lexeme

            self.match('id')
            self.match('=')

            f = self.Lexpr()

            self.symbol_table[name] = f

            position = f"at line: {self.next_symbol.lineno} and character position: {self.next_symbol.charpos}"
            tree = ASTNode(attributes={'type': 'ASSIGN', 'name': name, 'position': position}, subnodes=[f])
            #print (tree)
            return tree

        elif self.next_symbol.token == 'print':
            self.match('print')
            f = self.Lexpr()
            position = f"at line: {self.next_symbol.lineno} and character position: {self.next_symbol.charpos}"
            tree = ASTNode(attributes={'type': 'PRINT', 'position': position}, subnodes=[f])
            #print (tree)
            return tree
        elif self.next_symbol.token == 'if':
            self.match('if')
            l = self.Lexpr()
            bs = self.Block_stmt()
            if self.next_symbol.token=='else':
                self.match('else')
                bs2 = self.Block_stmt()
                return ASTNode(attributes={'type': 'IFELSE'}, subnodes=[l,bs,bs2])
            return ASTNode(attributes={'type': 'IF'}, subnodes=[l,bs])
        elif self.next_symbol.token == 'while':
            self.match('while')
            l = self.Lexpr()
            bs = self.Block_stmt()
            return ASTNode(attributes={'type': 'WHILE'}, subnodes=[l,bs])
        elif self.next_symbol.token == 'return':
            self.match('return')
            f = self.Lexpr()
            return ASTNode(attributes={'type': 'RETURN'}, subnodes=[f])
        else:
            self.perror('id or print')

    def Factor(self):
        if self.next_symbol.token == '(':
            self.match('(')
            r = self.Lexpr()
            self.match(')')
            return r
        
        elif self.next_symbol.token == 'id':
            name = self.next_symbol.lexeme
            position = f"at line: {self.next_symbol.lineno} and character position: {self.next_symbol.charpos}"
            self.match('id')
            iod = self.id_or_call()

            if iod is None:
                return ASTNode(attributes={'type': 'DEREF', 'name': name, 'position': position})
            else:
                return ASTNode(attributes={'type': 'FCALL', 'name': name, 'position': position}, subnodes=iod)
        
        elif self.next_symbol.token == 'NUMBER':
            num = float(self.next_symbol.lexeme)
            self.match('NUMBER')
            return ASTNode(attributes={'type': 'NUMBER', 'value': num})
        else:
            self.perror('ATOM (, id or NUMBER')

    def id_or_call(self):
        if self.next_symbol.token == '(':
            self.match('(')
            al = self.Arg_list()
            self.match(')')
            return al
        elif self.next_symbol.token in ["*", "/", "+", "-", "==", "!=", ">", "<", ">=", "<=", "and", "or", "{", "}", ",", ")", "function", "id", "print", "if", "while", "return", "else", None]:
            return 
        else:
            self.perror('id or call')
        
    def Arg_list(self):
        if self.next_symbol.token in ["not", "(", "id", "NUMBER"]:
            lexpr = self.Lexpr()
            atail = self.Arg_tail()
            return [lexpr] + atail
        elif self.next_symbol.token in [")"]:
            return []
        else:
            self.perror('Arg_list')
        
    def Arg_tail(self):
        if self.next_symbol.token == ",":
            self.match(",")
            lexpr = self.Lexpr()
            atail = self.Arg_tail()
            return [lexpr] + atail
        elif self.next_symbol.token in [")"]:
            return []
        else: 
            self.perror(', or )')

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
        if self.next_symbol.token in ["(", "id", "NUMBER", "+", "-"]:
            f = self.Term()

            while self.next_symbol.token in ["+", "-"]:
                op = self.Addop()
                f2 = self.Term()
                position = f"at line: {self.next_symbol.lineno} and character position: {self.next_symbol.charpos}"
                f = ASTNode(attributes={'type': 'OP', 'func': op, 'position': position}, subnodes=[f,f2])

            return f
        else:
            self.perror('EXPR (, id or NUMBER')

    def Term(self):
        if self.next_symbol.token in ['(', 'id', 'NUMBER', "+", "-"]:
            f = self.Factor()

            while self.next_symbol.token in ["*", "/"]:
                position = f"at line: {self.next_symbol.lineno} and character position: {self.next_symbol.charpos}"
                op = self.Mulop()
                f2 = self.Factor()
                f = ASTNode(attributes={'type': 'OP', 'func': op, "position": position}, subnodes=[f,f2])

            return f
        else:
            self.perror('TERM (, id or NUMBER')

    def Lexpr (self):
        if self.next_symbol.token in ["(",'not','id','NUMBER']:
            t = self.Lterm()
            tt = self.Lterm_tail()
            if tt is None:
                return t
            else:
                return ASTNode(attributes={'type': 'OR'}, subnodes=[t,tt])
        else :
            self.perror('LTERM (, id or NUMBER')
        
    def Lterm_tail (self):
        if self.next_symbol.token == 'or':
            self.match('or')
            e = self.Lexpr()
            return e
        elif self.next_symbol.token in ("{", "}", "if", "while", "print", ")", "id", None, ",", "function", "else", "return"):
            return 
        else :
            raise ParseError("perror LTERM_TAIL")
    def Lterm (self):
        if self.next_symbol.token in ["(", "id", "NUMBER", 'not']:
            f = self.Lfactor()
            ft = self.Lfactor_tail()
            if ft is None:
                return f
            else:
                return ASTNode(attributes={'type': 'AND'}, subnodes=[f,ft])
        else :
            self.perror('LTERM (, id or NUMBER')
    def Lfactor_tail (self):
        if self.next_symbol.token == 'and':
            self.match('and')
            t = self.Lterm()
            return t
        elif self.next_symbol.token in ("{", "}", "if", "while", ")","or","id","print", None, ",", "function", "else", "return"):
            return 
        else : 
            raise ParseError("perror LFACTOR_TAIL")

    def Lfactor (self):
        if self.next_symbol.token == 'not':
            self.match('not')
            f = self.Lfactor()
            return ASTNode(attributes={'type': 'NOT'}, subnodes=[f])
        elif self.next_symbol.token in ('(', 'id', 'NUMBER'):
            e = self.Expr()
            r = self.Rest()
            if r is None : 
                return e
            else :
                return ASTNode(attributes={'type': 'CMP', 'condition': r[0]}, subnodes=[e,r[1]])
        else :
            self.perror('LFACTOR (, id or NUMBER')

    def Rest (self):
            if self.next_symbol.token in ('==', '!=', '<=', '>=', '<', '>'):
                r = self.Relop()
                e = self.Expr()
                return r,e
            elif self.next_symbol.token in ("{", "}", "if", "while", 'and', 'or',')', 'id', None, 'print', ",", "function", "else", "return"):
                return 
            else :
                raise ParseError("perror Rest")

    def Relop (self):
            if self.next_symbol.token == '==':
                self.match('==')
                return '=='
            elif self.next_symbol.token == '!=':
                self.match('!=')
                return '!='
            elif self.next_symbol.token == '<=':
                self.match('<=')
                return '<='
            elif self.next_symbol.token == '>=':
                self.match('>=')
                return '>='
            elif self.next_symbol.token == '<':
                self.match('<')
                return '<'
            elif self.next_symbol.token == '>':
                self.match('>')
                return '>'
            
    def Block_stmt(self):
        if self.next_symbol.token in ["id", "print", "if", "while", "return"]:
            s = self.Stmt()
            return ASTNode(attributes={'type': 'BS'}, subnodes=[s])
        elif self.next_symbol.token == "{":
            self.match("{")
            sl = self.Stmt_list()
            self.match("}")
            return ASTNode(attributes={'type': 'BS'}, subnodes=sl)
        else:
            self.perror('perror Block_stmt')    
    

text = """
function um(x)
 return 0-x
function cube(x) {
 return x*x*x
}
a = 2 + 7.55*44
print a
if a-7!=3 or a<355 {
 b = 3*(a-99.01)
 it = 5
 while it>0 {
 print cube(um(it+b*0.23))
 it = it - 1
 }
}
else
 print a-3.14
"""

t = Tokenizer()

t.pattern("[0-9]+([.][0-9]+)?", "NUMBER")
t.pattern("[a-zA-Z_][a-zA-Z0-9_]*", "id", keywords=["print", "and", "or", "not", "if", "while", "else", "function", "return"])
# t.pattern(r"\*\*", "POWER")
t.pattern("==|!=|<=|>=", TokenAction.TEXT) 
t.pattern("[<>]=?", TokenAction.TEXT)
t.pattern("[+\\-*/%()={},]", TokenAction.TEXT)

t.pattern(r'\s+', TokenAction.IGNORE)
t.pattern('.',TokenAction.ERROR)


scanner = t.scan(text)

parser = MyParser(scanner)


class RunError(Exception):
    pass

class MyInrerpreter :

    def __init__(self):
        self.symbol_table = {}

    def run(self, ast_list) :
        self.execute_statements(ast_list)

    def execute_statements(self, ast_list) :
        for astnode in ast_list :
            if astnode.attributes['type'] == 'ASSIGN' :
                name = astnode.attributes['name']
                value = self.evaluate_expression(astnode.subnodes[0])
                self.symbol_table[name] = value
                print (f"EXEC   {name} = {value}")
            elif astnode.attributes['type'] == 'IF' :
                value = self.evaluate_expression(astnode.subnodes[0])
                if value != 0 :
                    self.execute_statements(astnode.subnodes[1].subnodes)
            elif astnode.attributes['type'] == 'IFELSE' :
                value = self.evaluate_expression(astnode.subnodes[0])
                if value != 0 :
                    self.execute_statements(astnode.subnodes[1].subnodes)
                else :
                    self.execute_statements(astnode.subnodes[2].subnodes)
            elif astnode.attributes['type'] == 'WHILE' :
                value = self.evaluate_expression(astnode.subnodes[0])
                while value != 0 :
                    self.execute_statements(astnode.subnodes[1].subnodes)
                    value = self.evaluate_expression(astnode.subnodes[0])

            else :
                value = self.evaluate_expression(astnode.subnodes[0])
                print (f"EXEC   print {value}")         
    def evaluate_expression(self, astnode) :
        if astnode.attributes['type'] == 'DEREF' :
            name = astnode.attributes['name']
            if name in self.symbol_table:
                return self.symbol_table[name]
            else:
                raise RunError(f'Undefined variable {name}')
        elif astnode.attributes['type'] == 'NUMBER' :
            return astnode.attributes['value']
        elif astnode.attributes['type'] == 'OP' :
            op = astnode.attributes['func']
            f1 = self.evaluate_expression(astnode.subnodes[0])
            f2 = self.evaluate_expression(astnode.subnodes[1])
            if op == '+' :
                return f1 + f2
            elif op == '-' :
                return f1 - f2
            elif op == '*' :
                return f1 * f2
            elif op == '/' :
                if f2 == 0:
                    raise RunError('Division by zero')
                else:
                    return f1 / f2
            elif op == '%' :
                return f1 % f2
            else :
                raise RunError(f'Unknown operator {op}')

        elif astnode.attributes['type'] == 'NOT' :
            f = self.evaluate_expression(astnode.subnodes[0])
            if f == 0:
                return 1
            return 0
            
        elif astnode.attributes['type'] == 'OR' :
            f1 = self.evaluate_expression(astnode.subnodes[0])
            if f1 != 0 :
                return 1
            f2 = self.evaluate_expression(astnode.subnodes[1])
            return f2
            
        elif astnode.attributes['type'] == 'AND' :
            f1 = self.evaluate_expression(astnode.subnodes[0])
            if f1 == 0 :
                return 0
            f2 = self.evaluate_expression(astnode.subnodes[1])
            return f2
            
        elif astnode.attributes['type'] == 'CMP' :
            f1 = self.evaluate_expression(astnode.subnodes[0])
            f2 = self.evaluate_expression(astnode.subnodes[1])
            if astnode.attributes['condition'] == '==' :
                if f1 == f2 :
                    return 1
                else :
                    return 0
            elif astnode.attributes['condition'] == '!=' :
                if f1 != f2 :
                    return 1
                else :
                    return 0
            elif astnode.attributes['condition'] == '<=' :
                if f1 <= f2 :
                    return 1
                else :
                    return 0
            elif astnode.attributes['condition'] == '>=' :
                if f1 >= f2 :
                    return 1
                else :
                    return 0
            elif astnode.attributes['condition'] == '<' :
                if f1 < f2 :
                    return 1
                else :
                    return 0
            elif astnode.attributes['condition'] == '>' :
                if f1 > f2 :
                    return 1
                else :
                    return 0
                
try:
    parse_code = parser.parse()
    #print ("parsed code:", parse_code)

    # print(parser.symbol_table)
except (TokenizerError, ParseError, RunError) as e:
    print(e)
else :
    # interpreter = MyInrerpreter()
    # try :
    #     interpreter.run(parse_code)
    # except RunError as e :
    #     print (e)
    # for ast in parse_code:
    #     print(ast)
    for key, (parameters, astlist) in parse_code.items():
        print(f"Function: {key}, Parameters: {parameters}")
        for ast in astlist:
            print(ast)
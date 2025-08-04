"""
Mini compilador en consola.
Características:
- Analizador léxico
- Analizador sintáctico
- Analizador semántico
- Tabla de símbolos
- Generación de código intermedio
"""

import re
import sys

# =====================
# ANÁLISIS LÉXICO
# =====================
TOKEN_SPEC = [
    ('NUMBER',   r'\d+'),
    ('ID',       r'[a-zA-Z_]\w*'),
    ('ASSIGN',   r'='),
    ('END',      r';'),
    ('OP',       r'[+\-*/]'),
    ('SKIP',     r'[ \t]+'),
    ('NEWLINE',  r'\n'),
    ('MISMATCH', r'.'),
]

token_regex = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in TOKEN_SPEC)

def lexer(code):
    tokens = []
    for mo in re.finditer(token_regex, code):
        kind = mo.lastgroup
        value = mo.group()
        if kind == 'NUMBER':
            value = int(value)
        if kind in ('SKIP', 'NEWLINE'):
            continue
        elif kind == 'MISMATCH':
            raise RuntimeError(f'Caracter inesperado: {value}')
        tokens.append((kind, value))
    return tokens

# =====================
# ANÁLISIS SINTÁCTICO
# =====================
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.symbol_table = {}

    def current_token(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else (None, None)

    def match(self, expected_type):
        tok_type, tok_value = self.current_token()
        if tok_type == expected_type:
            self.pos += 1
            return tok_value
        raise SyntaxError(f'Error de sintaxis: se esperaba {expected_type}, se obtuvo {tok_type}')

    def parse(self):
        ast = []
        while self.pos < len(self.tokens):
            ast.append(self.assignment())
        return ast

    def assignment(self):
        var_name = self.match('ID')
        self.match('ASSIGN')
        expr = self.expression()
        self.match('END')
        return ('assign', var_name, expr)

    def expression(self):
        term = self.term()
        while True:
            tok_type, _ = self.current_token()
            if tok_type == 'OP':
                op = self.match('OP')
                right = self.term()
                term = ('binop', op, term, right)
            else:
                break
        return term

    def term(self):
        tok_type, tok_value = self.current_token()
        if tok_type == 'NUMBER':
            self.match('NUMBER')
            return ('num', tok_value)
        elif tok_type == 'ID':
            self.match('ID')
            return ('var', tok_value)
        else:
            raise SyntaxError(f'Término inesperado: {tok_type}')

# =====================
# ANÁLISIS SEMÁNTICO
# =====================
def semantic_analysis(ast, symbol_table):
    for node in ast:
        if node[0] == 'assign':
            var_name = node[1]
            expr = node[2]
            validate_expr(expr, symbol_table)
            symbol_table[var_name] = 'int'

def validate_expr(expr, symbol_table):
    if expr[0] == 'num':
        return
    elif expr[0] == 'var':
        var = expr[1]
        if var not in symbol_table:
            raise NameError(f'Variable no declarada: {var}')
    elif expr[0] == 'binop':
        _, _, left, right = expr
        validate_expr(left, symbol_table)
        validate_expr(right, symbol_table)

# =====================
# GENERACIÓN DE CÓDIGO INTERMEDIO
# =====================
def generate_intermediate(ast):
    code = []
    for stmt in ast:
        if stmt[0] == 'assign':
            var, expr = stmt[1], stmt[2]
            expr_code = generate_expr(expr)
            code.extend(expr_code)
            code.append(f'STORE {var}')
    return code

def generate_expr(expr):
    if expr[0] == 'num':
        return [f'PUSH {expr[1]}']
    elif expr[0] == 'var':
        return [f'LOAD {expr[1]}']
    elif expr[0] == 'binop':
        _, op, left, right = expr
        code = generate_expr(left)
        code.extend(generate_expr(right))
        code.append(f'OP {op}')
        return code

# =====================
# PROGRAMA PRINCIPAL
# =====================
if __name__ == '__main__':
    print("Introduce el código (finaliza con una línea vacía):")
    lines = []
    while True:
        line = input()
        if not line.strip():
            break
        lines.append(line)
    source = '\n'.join(lines)

    try:
        tokens = lexer(source)
        parser = Parser(tokens)
        ast = parser.parse()
        semantic_analysis(ast, parser.symbol_table)
        print("\nAnálisis semántico exitoso. Tabla de símbolos:")
        for k, v in parser.symbol_table.items():
            print(f'  {k}: {v}')
        print("\nCódigo intermedio generado:")
        for line in generate_intermediate(ast):
            print(" ", line)
    except Exception as e:
        print("Error:", e)

"""main.py: testes para impl. do ~orgparser~"""

import parser.ast
from parser.lexer import Scanner
from parser.lexer.token import Token
from parser.lexer.lexer import Lexer
from parser.parser.parser import Parser

data: str = """#+TITLE: Projeto

* TODO Implementar parser :python:

:PROPERTIES:
:ID: abc
:OWNER: me
:END:

Texto.

** DONE Lexer

Mais texto."""

if __name__ == '__main__':
    #   scanning
    lines = list(Scanner.from_text(data))
    
    tokens = Lexer.tokenize(source=lines);
    
    #   parsing
    ast = Parser.from_tokens(tokens).parse();
    
    #   printing
    print(ast.dump())
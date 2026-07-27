"""main.py: testes para impl. do ~orgparser~"""

import parser.ast
from parser.lexer import Scanner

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
    lines = Scanner.from_text(data)
    for line in lines:
        print(line)
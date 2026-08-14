"""parser/lexer/exceptions.py

Exceções levantadas pelo pipeline de lexing/scanning.
"""

from __future__ import annotations

__author__   = 'n-rosenthal'
__version__  = '0.2'
__date__     = '2026-08-14'

from pathlib import Path

class LexerException(Exception):
    """Classe base para tipos exceção do módulo ~parser.lexer~"""
    def __init__(self, file: str | Path, line: int, msg: str):
        self.file = Path(file)
        self.line = line
        self.msg = msg

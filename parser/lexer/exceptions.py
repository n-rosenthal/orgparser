"""parser/lexer/exceptions.py

Exceções levantadas pelo pipeline de lexing/scanning.
"""

from __future__ import annotations


class IllegalFileException(Exception):
    """Levantada quando um arquivo-fonte não pode ser lido ou é inválido."""

    def __init__(self, file: str, message: str):
        self.file = file
        self.message = message
        super().__init__(message)

    def __str__(self) -> str:
        return self.message
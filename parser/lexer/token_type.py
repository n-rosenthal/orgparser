"""parser/lexer/token_type.py

Definições de tipos de token para o módulo `parser.lexer`.
"""

from enum import Enum

class TokenType(Enum):
    DOCUMENT_METADATA = "DOCUMENT_METADATA"

    HEADLINE = "HEADLINE"

    PLANNING = "PLANNING"

    DRAWER_BEGIN = "DRAWER_BEGIN"
    DRAWER_END   = "DRAWER_END"

    PROPERTY = "PROPERTY"

    BLOCK_BEGIN = "BLOCK_BEGIN"
    BLOCK_END   = "BLOCK_END"

    LIST_ITEM = "LIST_ITEM"

    TABLE_ROW = "TABLE_ROW"

    TEXT = "TEXT"

    EOF = "EOF"
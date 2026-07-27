"""parser/lexer/token.py

Definições de tokens produzidos pelo lexer.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from parser.lexer.token_type import TokenType
@dataclass(slots=True, frozen=True)
class Span:
    """Intervalo ocupado por um token no documento fonte."""

    line: int
    column: int

    end_line: int
    end_column: int

    def __str__(self) -> str:
        return (
            f"{self.line}:{self.column}"
            f"-{self.end_line}:{self.end_column}"
        )


# ============================================================================
# Token payloads
# ============================================================================

@dataclass(slots=True, frozen=True)
class MetadataData:
    key: str
    value: str


@dataclass(slots=True, frozen=True)
class PropertyData:
    key: str
    value: str


@dataclass(slots=True, frozen=True)
class DrawerData:
    name: str


@dataclass(slots=True, frozen=True)
class HeadlineData:
    level: int

    keyword: str | None

    priority: str | None

    title: str

    tags: list[str]


# Tokens
TokenValue = (
    HeadlineData
    | MetadataData
    | PropertyData
    | DrawerData
    | str
    | None
)
"""Valor que pode ser assumido pelo conteúdo de um Token."""

@dataclass(slots=True, frozen=True)
class Token:
    """Token produzido por um lexer a partir de um iterador de linhas de um documento ~.org~ fonte."""
    type:   TokenType
    value:  TokenValue = None
    span:   Span | None = None
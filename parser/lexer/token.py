"""parser/lexer/token.py

Definições de tokens produzidos pelo lexer.
"""

__author__  = 'n-rosenthal'
__version__ = '0.2'
__date__    = '2026-08-06'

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
class PlanningData:
    """Payload para uma linha de planning (pode conter múltiplas entradas)."""
    entries: dict[str, str]  # ex.: {"SCHEDULED": "<2026-08-10 Mon>"}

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
type TokenValue = (
    HeadlineData
    | MetadataData
    | PropertyData
    | PlanningData
    | DrawerData
    | str
    | None
)
"""Valor que pode ser assumido pelo conteúdo de um Token."""


@dataclass(slots=True, frozen=True)
class Token:
    """Token produzido por um lexer a partir de um iterador de linhas de um documento ~.org~ fonte."""
    type:  TokenType
    value: TokenValue = None
    span:  Span | None = None
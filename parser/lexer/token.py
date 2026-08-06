"""parser/lexer/token.py

Definições de tokens produzidos pelo lexer.
"""

__author__  = "n-rosenthal"
__version__ = "0.2"
__date__    = "2026-08-06"

from dataclasses import dataclass, field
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
class PlanningData:
    """
    Payload para uma linha de planning. Uma única linha pode conter
    múltiplas entradas, ex.: `SCHEDULED: <...> DEADLINE: <...>`.
    """
    entries: dict[str, str] = field(default_factory=dict)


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


@dataclass(slots=True, frozen=True)
class BlockData:
    """Payload para `#+BEGIN_<name> ...` / `#+END_<name>`."""
    name: str
    arguments: str = ""


@dataclass(slots=True, frozen=True)
class ListItemData:
    """Payload para um item de lista (`- foo`, `1. foo`, `+ [ ] foo`)."""
    indent: int
    bullet: str
    checkbox: str | None
    content: str


@dataclass(slots=True, frozen=True)
class TableRowData:
    """
    Payload para uma linha de tabela (`| a | b | c |`) ou separador
    (`|---+---|`). `raw` preserva o texto original da linha para
    separadores, já que sua estrutura (posição dos `+`) não é
    reconstruível a partir de `cells` (vazio nesse caso).
    """
    cells: list[str]
    is_separator: bool = False
    raw: str = ""


# Tokens
TokenValue = (
    HeadlineData
    | MetadataData
    | PropertyData
    | PlanningData
    | DrawerData
    | BlockData
    | ListItemData
    | TableRowData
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
"""~parser/ast.py~
Definição das classes necessárias para, dado um documento ~.org~, construir uma árvore de sintaxe abstrata (AST) a partir do documento.

@author: n-rosenthal
@version: 0.1
@date: 2026-07-24
"""

from dataclasses import dataclass, field
from pathlib import Path

@dataclass(slots=True)
class OrgProperty:
    key: str
    value: str


@dataclass(slots=True)
class OrgLogEntry:
    raw: str


@dataclass(slots=True)
class OrgHeadline:
    level: int
    keyword: str | None
    priority: str | None

    title: str

    tags: list[str] = field(default_factory=list)

    properties: dict[str, str] = field(default_factory=dict)

    planning: dict[str, str] = field(default_factory=dict)

    logbook: list[OrgLogEntry] = field(default_factory=list)

    body: list[str] = field(default_factory=list)

    children: list["OrgHeadline"] = field(default_factory=list)

    parent: "OrgHeadline | None" = None

    line_begin: int = 0
    line_end: int = 0


@dataclass(slots=True)
class OrgDocument:
    path: Path
    metadata: dict[str, str] = field(default_factory=dict)
    headlines: list[OrgHeadline] = field(default_factory=list)

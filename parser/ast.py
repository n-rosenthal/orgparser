"""parser/ast.py
Árvore de Sintaxe Abstrata (AST) para documentos Org.
Além de armazenar dados, fornecemos operações de navegação, consulta e inspeção que serão utilizadas pelos Visitors, TaskExtractor e Synchronizer.

@author: n-rosenthal
@version: 0.2
@date: 2026-07-27
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Generator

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
    
    # ------------------------------------------------------------------
    # Convenience properties
    # ------------------------------------------------------------------

    @property
    def id(self) -> str | None:
        """Retorna o ID Org (:ID:)."""
        return self.properties.get("ID")

    @property
    def custom_id(self) -> str | None:
        return self.properties.get("CUSTOM_ID")

    @property
    def todo_state(self) -> str | None:
        return self.keyword

    @property
    def is_task(self) -> bool:
        return self.keyword is not None

    @property
    def is_root(self) -> bool:
        return self.parent is None

    @property
    def is_leaf(self) -> bool:
        return len(self.children) == 0

    @property
    def depth(self) -> int:
        """Profundidade na árvore (raiz = 0)."""
        depth = 0

        node = self.parent

        while node is not None:
            depth += 1
            node = node.parent

        return depth

    @property
    def path(self) -> tuple[str, ...]:
        """
        Caminho desde a raiz até esta headline.

        Exemplo:

            ("Projeto", "Parser", "Lexer")
        """

        result: list[str] = []

        node: OrgHeadline | None = self

        while node is not None:
            result.append(node.title)
            node = node.parent

        result.reverse()

        return tuple(result)

    # ------------------------------------------------------------------
    # Navigation
    # ------------------------------------------------------------------

    def walk(self) -> Generator["OrgHeadline", None, None]:
        """
        Percorre a subárvore em pré-ordem.

        self
          ↓
        filho 1
          ↓
        netos
          ↓
        filho 2
        """

        yield self

        for child in self.children:
            yield from child.walk()

    def ancestors(self) -> Generator["OrgHeadline", None, None]:
        """Itera sobre os ancestrais."""

        node = self.parent

        while node is not None:
            yield node
            node = node.parent

    def descendants(self) -> Generator["OrgHeadline", None, None]:
        """Itera apenas sobre os descendentes."""

        for child in self.children:
            yield child
            yield from child.descendants()

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------

    def find_title(self, title: str) -> "OrgHeadline | None":

        for node in self.walk():
            if node.title == title:
                return node

        return None

    def find_id(self, id_: str) -> "OrgHeadline | None":

        for node in self.walk():
            if node.id == id_:
                return node

        return None

    def find_tag(self, tag: str) -> list["OrgHeadline"]:

        return [
            node
            for node in self.walk()
            if tag in node.tags
        ]

    # ------------------------------------------------------------------
    # Pretty printing
    # ------------------------------------------------------------------

    def dump(self, indent: int = 0) -> str:

        prefix = "  " * indent

        stars = "*" * self.level

        parts = [stars]

        if self.keyword:
            parts.append(self.keyword)

        if self.priority:
            parts.append(f"[#{self.priority}]")

        parts.append(self.title)

        if self.tags:
            parts.append(
                ":" + ":".join(self.tags) + ":"
            )

        lines = [
            prefix + " ".join(parts)
        ]

        if self.properties:

            lines.append(prefix + "  :PROPERTIES:")

            for key, value in self.properties.items():
                lines.append(
                    prefix +
                    f"  :{key}: {value}"
                )

            lines.append(prefix + "  :END:")

        if self.body:

            lines.append("")

            for line in self.body:
                lines.append(prefix + "  " + line)

        for child in self.children:

            lines.append("")
            lines.append(child.dump(indent))

        return "\n".join(lines)

    # ------------------------------------------------------------------

    def __repr__(self):

        return (
            f"OrgHeadline("
            f"title={self.title!r}, "
            f"level={self.level}, "
            f"children={len(self.children)})"
        )



# ---------------------------------------------------------------------------
# Document
# ---------------------------------------------------------------------------

@dataclass(slots=True)
class OrgDocument:
    path: Path

    metadata: dict[str, str] = field(default_factory=dict)

    headlines: list[OrgHeadline] = field(default_factory=list)

    # ------------------------------------------------------------------
    # Traversal
    # ------------------------------------------------------------------

    def walk(self) -> Generator[OrgHeadline, None, None]:
        """Percorre todas as headlines do documento."""

        for headline in self.headlines:
            yield from headline.walk()

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------

    def find_id(self, id_: str) -> OrgHeadline | None:

        for headline in self.walk():
            if headline.id == id_:
                return headline

        return None

    def find_title(self, title: str) -> OrgHeadline | None:

        for headline in self.walk():
            if headline.title == title:
                return headline

        return None

    def find_tag(self, tag: str) -> list[OrgHeadline]:

        return [
            headline
            for headline in self.walk()
            if tag in headline.tags
        ]

    def find_keyword(self, keyword: str) -> list[OrgHeadline]:

        return [
            headline
            for headline in self.walk()
            if headline.keyword == keyword
        ]

    # ------------------------------------------------------------------
    # Pretty printer
    # ------------------------------------------------------------------

    def dump(self) -> str:

        lines: list[str] = []

        for key, value in self.metadata.items():
            lines.append(f"#+{key}: {value}")

        if self.metadata:
            lines.append("")

        for headline in self.headlines:
            lines.append(headline.dump())
            lines.append("")

        return "\n".join(lines).rstrip()

    # ------------------------------------------------------------------

    def __iter__(self):
        return self.walk()

    def __len__(self):
        return sum(1 for _ in self.walk())

    def __repr__(self):

        return (
            f"OrgDocument("
            f"path={self.path!s}, "
            f"headlines={len(self.headlines)}, "
            f"nodes={len(self)})"
        )
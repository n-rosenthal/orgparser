"""parser/ast.py

Árvore de Sintaxe Abstrata (AST) para documentos Org.

A AST representa um documento Org de forma estruturada e independente de sua
representação textual. Ela fornece operações de navegação, consulta e
modificação que serão utilizadas pelo Parser, Writer, Visitors,
TaskExtractor e Synchronizer.

@author: n-rosenthal
@version: 0.4
@date: 2026-08-05
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Generator


# ===========================================================================
# Drawer
# ===========================================================================

@dataclass(slots=True)
class OrgDrawer:
    """
    Representa um drawer arbitrário do Org-mode.

    Exemplos::

        :PROPERTIES:
        :ID: 123
        :CUSTOM_ID: parser
        :END:

        :LOGBOOK:
        CLOCK: ...
        :END:

        :RESULTS:
        ...
        :END:
    """

    name: str

    #
    # Drawers estruturados (ex.: PROPERTIES)
    #
    metadata: dict[str, str] = field(default_factory=dict)

    #
    # Conteúdo textual (LOGBOOK, RESULTS, CUSTOM...)
    #
    content: list[str] = field(default_factory=list)

    @property
    def is_structured(self) -> bool:
        return bool(self.metadata)

    @property
    def is_empty(self) -> bool:
        return not self.metadata and not self.content

    def __repr__(self) -> str:
        return (
            f"OrgDrawer("
            f"name={self.name!r}, "
            f"metadata={len(self.metadata)}, "
            f"content={len(self.content)})"
        )
    
    def serialize(self) -> list[str]:
        lines = [f":{self.name}:"]

        if self.metadata:

            for key, value in self.metadata.items():
                lines.append(f":{key}: {value}")

        else:

            lines.extend(self.content)

        lines.append(":END:")

        return lines


# ===========================================================================
# Headline
# ===========================================================================

@dataclass(slots=True)
class OrgHeadline:

    # ------------------------------------------------------------------
    # Structural information
    # ------------------------------------------------------------------

    level: int
    keyword: str | None
    priority: str | None

    title: str

    tags: list[str] = field(default_factory=list)

    planning: dict[str, str] = field(default_factory=dict)

    drawers: list[OrgDrawer] = field(default_factory=list)

    body: list[str] = field(default_factory=list)

    children: list["OrgHeadline"] = field(default_factory=list)

    parent: "OrgHeadline | None" = None

    line_begin: int = 0
    line_end: int = 0

    # ------------------------------------------------------------------
    # Drawer API
    # ------------------------------------------------------------------

    def drawer(
        self,
        name: str,
    ) -> OrgDrawer | None:

        name = name.upper()

        for drawer in self.drawers:
            if drawer.name.upper() == name:
                return drawer

        return None

    def has_drawer(self, name: str) -> bool:
        return self.drawer(name) is not None

    def ensure_drawer(self, name: str) -> OrgDrawer:
        """
        Obtém um drawer existente ou cria um novo.
        """

        drawer = self.drawer(name)

        if drawer is None:
            drawer = OrgDrawer(name=name.upper())
            self.drawers.append(drawer)

        return drawer

    def remove_drawer(self, name: str) -> None:
        """
        Remove um drawer pelo nome.
        """

        name = name.upper()

        self.drawers[:] = [
            drawer
            for drawer in self.drawers
            if drawer.name.upper() != name
        ]

    # ------------------------------------------------------------------
    # Convenience properties
    # ------------------------------------------------------------------

    @property
    def properties(self) -> dict[str, str]:
        drawer = self.drawer("PROPERTIES")

        if drawer is None:
            return {}

        return drawer.metadata

    @property
    def logbook(self) -> OrgDrawer | None:
        return self.drawer("LOGBOOK")

    @property
    def id(self) -> str | None:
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
        return not self.children

    @property
    def depth(self) -> int:

        depth = 0

        node = self.parent

        while node is not None:
            depth += 1
            node = node.parent

        return depth

    @property
    def path(self) -> tuple[str, ...]:

        path: list[str] = []

        node: OrgHeadline | None = self

        while node is not None:
            path.append(node.title)
            node = node.parent

        path.reverse()

        return tuple(path)

    # ------------------------------------------------------------------
    # Navigation
    # ------------------------------------------------------------------

    def walk(self) -> Generator["OrgHeadline", None, None]:
        """
        Percorre a subárvore em pré-ordem.
        """

        yield self

        for child in self.children:
            yield from child.walk()

    def ancestors(self) -> Generator["OrgHeadline", None, None]:

        node = self.parent

        while node is not None:
            yield node
            node = node.parent

    def descendants(self) -> Generator["OrgHeadline", None, None]:

        for child in self.children:
            yield child
            yield from child.descendants()

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------

    def find_title(
        self,
        title: str,
    ) -> "OrgHeadline | None":

        for node in self.walk():
            if node.title == title:
                return node

        return None

    def find_id(
        self,
        id_: str,
    ) -> "OrgHeadline | None":

        for node in self.walk():
            if node.id == id_:
                return node

        return None

    def find_tag(
        self,
        tag: str,
    ) -> list["OrgHeadline"]:

        return [
            node
            for node in self.walk()
            if tag in node.tags
        ]

    # ------------------------------------------------------------------
    # Pretty printer
    # ------------------------------------------------------------------

    def dump(
        self,
        indent: int = 0,
    ) -> str:

        prefix = "  " * indent

        parts = [
            "*" * self.level
        ]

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

        #
        # Planning
        #
        for key, value in self.planning.items():
            lines.append(
                prefix + f"{key}: {value}"
            )

        #
        # Drawers
        #
        for drawer in self.drawers:

            lines.append(
                prefix + f":{drawer.name}:"
            )

            if drawer.metadata:

                for key, value in drawer.metadata.items():
                    lines.append(
                        prefix + f":{key}: {value}"
                    )

            else:

                for line in drawer.content:
                    lines.append(prefix + line)

            lines.append(prefix + ":END:")

        #
        # Body
        #
        if self.body:

            lines.append("")

            for line in self.body:
                lines.append(prefix + line)

        #
        # Children
        #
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


# ===========================================================================
# Document
# ===========================================================================

@dataclass(slots=True)
class OrgDocument:

    path: Path

    metadata: dict[str, str] = field(default_factory=dict)

    #
    # Drawers em nível de documento (antes da primeira headline),
    # ex.: as propriedades de arquivo `:PROPERTIES:`.
    #
    drawers: list[OrgDrawer] = field(default_factory=list)

    headlines: list[OrgHeadline] = field(default_factory=list)

    # ------------------------------------------------------------------
    # Drawer API
    # ------------------------------------------------------------------

    def drawer(
        self,
        name: str,
    ) -> OrgDrawer | None:

        name = name.upper()

        for drawer in self.drawers:
            if drawer.name.upper() == name:
                return drawer

        return None

    def has_drawer(self, name: str) -> bool:
        return self.drawer(name) is not None

    def ensure_drawer(self, name: str) -> OrgDrawer:
        """
        Obtém um drawer em nível de documento ou cria um novo.
        """

        drawer = self.drawer(name)

        if drawer is None:
            drawer = OrgDrawer(name=name.upper())
            self.drawers.append(drawer)

        return drawer

    # ------------------------------------------------------------------
    # Traversal
    # ------------------------------------------------------------------

    def walk(self) -> Generator[OrgHeadline, None, None]:

        for headline in self.headlines:
            yield from headline.walk()

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------

    def find_id(self, id_: str) -> OrgHeadline | None:

        for node in self.walk():
            if node.id == id_:
                return node

        return None

    def find_title(self, title: str) -> OrgHeadline | None:

        for node in self.walk():
            if node.title == title:
                return node

        return None

    def find_tag(self, tag: str) -> list[OrgHeadline]:

        return [
            node
            for node in self.walk()
            if tag in node.tags
        ]

    def find_keyword(self, keyword: str) -> list[OrgHeadline]:

        return [
            node
            for node in self.walk()
            if node.keyword == keyword
        ]

    # ------------------------------------------------------------------
    # Pretty printer
    # ------------------------------------------------------------------

    def dump(self) -> str:

        lines: list[str] = []

        #
        # Drawers em nível de documento
        # (reproduzidos antes de qualquer conteúdo).
        #
        for drawer in self.drawers:
            lines.extend(drawer.serialize())

        for key, value in self.metadata.items():
            lines.append(f"#+{key}: {value}")

        if (self.drawers or self.metadata) and self.headlines:
            lines.append("")

        for i, headline in enumerate(self.headlines):

            lines.append(headline.dump())

            if i != len(self.headlines) - 1:
                lines.append("")

        return "\n".join(lines)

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


type OrgElement = OrgDocument | OrgHeadline | OrgDrawer
"""`OrgElement` type:
An `OrgElement` is
    an `OrgDocument`, or
    an `OrgHeadline`, or
    an `OrgDrawer`.
"""
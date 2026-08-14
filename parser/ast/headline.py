"""parser/ast/headline.py
Headlines (nós de árvore) de um documento Org.
"""
from __future__ import annotations

__author__  = "n-rosenthal"
__version__ = "0.4"
__date__    = "2026-08-14"

from dataclasses import dataclass, field
from typing import Generator

from .drawer import OrgDrawer
from ._interfaces import DrawerContainerMixin, SearchableMixin


@dataclass(slots=True)
class OrgHeadline(DrawerContainerMixin, SearchableMixin):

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
            lines.extend(prefix + line for line in drawer.serialize())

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

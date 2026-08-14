"""parser/ast/document.py
Documento Org completo (raiz da AST).
"""
from __future__ import annotations

__author__  = "n-rosenthal"
__version__ = "0.4"
__date__    = "2026-08-14"

from dataclasses import dataclass, field
from pathlib import Path
from typing import Generator

from .drawer import OrgDrawer
from .headline import OrgHeadline
from ._interfaces import DrawerContainerMixin


@dataclass(slots=True)
class OrgDocument(DrawerContainerMixin):

    path: Path

    metadata: dict[str, str] = field(default_factory=dict)

    #
    # Drawers em nível de documento (antes da primeira headline),
    # ex.: as propriedades de arquivo `:PROPERTIES:`.
    #
    drawers: list[OrgDrawer] = field(default_factory=list)

    headlines: list[OrgHeadline] = field(default_factory=list)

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
        return next((n for n in self.walk() if n.id == id_), None)

    def find_title(self, title: str) -> OrgHeadline | None:
        return next((n for n in self.walk() if n.title == title), None)

    def find_tag(self, tag: str) -> list[OrgHeadline]:
        return [n for n in self.walk() if tag in n.tags]

    def find_keyword(self, keyword: str) -> list[OrgHeadline]:
        return [n for n in self.walk() if n.keyword == keyword]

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

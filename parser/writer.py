"""parser/writer.py

Serializa uma AST Org novamente para o formato org-mode.
"""

from __future__ import annotations

__author__  = "n-rosenthal"
__version__ = "0.2"
__date__    = "2026-08-06"

from pathlib import Path
from abc import ABC, abstractmethod

from parser.ast import OrgDocument, OrgHeadline

class Writer:
    """
    Serializa uma AST Org novamente para o formato Org.
        OrgDocument
            │
            ▼
        Writer
            │
            ▼
        texto Org
    """

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def write(self, node: OrgDocument | OrgHeadline) -> str:

        if isinstance(node, OrgDocument):
            return "\n".join(self.write_document(node)).rstrip() + "\n"

        if isinstance(node, OrgHeadline):
            return "\n".join(self.write_headline(node)).rstrip() + "\n"

        raise TypeError(type(node))

    # ------------------------------------------------------------------

    def save(
        self,
        document: OrgDocument,
        path: Path | None = None,
    ) -> None:

        path = path or document.path
        path.write_text(
            self.write(document),
            encoding="utf-8",
        )

    # ------------------------------------------------------------------
    # Document
    # ------------------------------------------------------------------

    def write_document(
        self,
        document: OrgDocument,
    ) -> list[str]:

        lines: list[str] = []

        #
        # Document-level drawers (before first headline)
        #
        for drawer in document.drawers:
            lines.extend(drawer.serialize())

        #
        # Document metadata
        #
        for key, value in document.metadata.items():
            lines.append(f"#+{key}: {value}")

        if (document.drawers or document.metadata) and document.headlines:
            lines.append("")

        #
        # Top-level headlines
        #
        for index, headline in enumerate(document.headlines):

            lines.extend(self.write_headline(headline))

            if index != len(document.headlines) - 1:
                lines.append("")

        return lines

    # ------------------------------------------------------------------
    # Headline
    # ------------------------------------------------------------------

    def write_headline(
        self,
        headline: OrgHeadline,
    ) -> list[str]:

        lines: list[str] = []

        #
        # *** TODO [#A] Title :tag1:tag2:
        #
        parts = [
            "*" * headline.level
        ]

        if headline.keyword:
            parts.append(headline.keyword)

        if headline.priority:
            parts.append(f"[#{headline.priority}]")

        parts.append(headline.title)

        if headline.tags:
            parts.append(
                ":" + ":".join(headline.tags) + ":"
            )

        lines.append(" ".join(parts))

        #
        # Planning
        #
        for key, value in headline.planning.items():
            lines.append(f"{key}: {value}")

        #
        # Drawers
        #
        for drawer in headline.drawers:
            lines.extend(drawer.serialize())

        #
        # Body
        #
        if headline.body:

            lines.append("")
            lines.extend(headline.body)

        #
        # Children
        #
        for child in headline.children:

            lines.append("")
            lines.extend(
                self.write_headline(child)
            )

        return lines
    

class Printer(ABC):
    """
    Serializa uma AST Org para o formato Org e imprime no console.
    """

    @classmethod
    def format(
        cls,
        node:       OrgDocument | OrgHeadline,
        separator:  str = "\n",
    ) -> str:
        return separator.join(Writer().write(node).splitlines())
    
def as_str(
    node:       OrgDocument | OrgHeadline,
    separator:  str = "\n",
) -> str:
    return Printer.format(node, separator)
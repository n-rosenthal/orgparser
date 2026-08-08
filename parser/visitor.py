"""parser/visitor.py

Visitor genérico para a AST. Despacha por nome de classe
(`visit_<ClassName>`), o que permite estender a AST (ex.: `OrgList`,
`OrgTable`) sem precisar editar `visit()`."""

from __future__ import annotations

__author__  = "n-rosenthal"
__version__ = "0.2"
__date__    = "2026-08-06"

from parser.ast import OrgDocument, OrgHeadline, OrgDrawer


class OrgVisitor:
    """
    Visitor genérico para a AST. Despacha por nome de classe
    (`visit_<ClassName>`), o que permite estender a AST (ex.: `OrgList`,
    `OrgTable`) sem precisar editar `visit()`.
    """

    def visit(self, node):
        method = getattr(
            self,
            f"visit_{type(node).__name__}",
            self.generic_visit,
        )
        return method(node)

    def generic_visit(self, node):
        raise TypeError(type(node))

    def visit_OrgDocument(self, document: OrgDocument):
        for drawer in document.drawers:
            self.visit_OrgDrawer(drawer)

        for headline in document.headlines:
            self.visit(headline)

    def visit_OrgHeadline(self, headline: OrgHeadline):
        for drawer in headline.drawers:
            self.visit_OrgDrawer(drawer)

        for child in headline.children:
            self.visit(child)

    def visit_OrgDrawer(self, drawer: OrgDrawer):
        """Hook padrão (no-op); sobrescreva em subclasses conforme necessário."""
"""parser/visitor.py"""

from __future__ import annotations

from parser.ast import OrgDocument, OrgHeadline


class OrgVisitor:
    """
    Visitor genérico para a AST.
    """

    def visit(self, node):
        method = getattr(self, f"visit_{type(node).__name__}", self.generic_visit)
        return method(node)

    def visit_document(self, document: OrgDocument):

        for headline in document.headlines:
            self.visit(headline)

    def visit_headline(self, headline: OrgHeadline):
        for drawer in headline.drawers:
            self.visit_drawer(drawer)
        for child in headline.children:
            self.visit(child)

    def visit_drawer(self, drawer):
        pass

    def generic_visit(self, node):
        raise TypeError(type(node))
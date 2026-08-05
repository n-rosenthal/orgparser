"""parser/visitor.py"""

from __future__ import annotations

from parser.ast import OrgDocument, OrgHeadline


class OrgVisitor:
    """
    Visitor genérico para a AST.
    """

    def visit(self, node):

        if isinstance(node, OrgDocument):
            return self.visit_document(node)

        if isinstance(node, OrgHeadline):
            return self.visit_headline(node)

        raise TypeError(type(node))

    def visit_document(self, document: OrgDocument):

        for headline in document.headlines:
            self.visit(headline)

    def visit_headline(self, headline: OrgHeadline):

        for child in headline.children:
            self.visit(child)
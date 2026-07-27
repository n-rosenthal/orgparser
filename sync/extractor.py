"""sync/extractor.py"""

from __future__ import annotations

from parser.visitor import OrgVisitor
from parser.ast import OrgHeadline, OrgDocument
from model.task import Task


class TaskExtractor(OrgVisitor):
    """
    Extrai objetos Task a partir da AST.
    """

    def __init__(self):

        self.tasks: list[Task] = []

    @classmethod
    def extract(cls, document: OrgDocument):

        extractor = cls()

        extractor.visit(document)

        return extractor.tasks

    def visit_headline(self, headline: OrgHeadline):

        task = Task(

            id=headline.id,

            path=document_path(headline),

            title=headline.title,

            keyword=headline.keyword,

            priority=headline.priority,

            tags=list(headline.tags),

            properties=dict(headline.properties),

            body="\n".join(headline.body),

            line_begin=headline.line_begin,

            line_end=headline.line_end,

            parent_id=headline.parent.id if headline.parent else None,

        )

        self.tasks.append(task)

        super().visit_headline(headline)


def document_path(headline: OrgHeadline):
    """
    Retorna o caminho do documento.
    Será substituído futuramente quando
    a AST conhecer o documento raiz.
    """

    from pathlib import Path

    return Path("<memory>")
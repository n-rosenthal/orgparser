"""parser/lexer/lexer.py

Regras para identificação e transformação de lexemas em tokens pelo Lexer.
"""

__author__  = "n-rosenthal"
__version__ = "0.2"
__date__    = "2026-08-06"

from parser.lexer.rules import *
from parser.lexer.scanner import Scanner, SourceLine
from parser.lexer.token import Token, TokenType, Span


class Lexer:
    """Lexer para transformação de lexemas em tokens."""

    #   ordem importa: regras mais específicas primeiro; `TextRule` é o
    #   catch-all e deve permanecer por último.
    RULES = [
        MetadataRule(),
        HeadlineRule(),
        PlanningRule(),
        DrawerRule(),
        PropertyRule(),
        BlockRule(),
        TableRowRule(),
        ListItemRule(),
        TextRule(),
    ]

    def __call__(self, source: list[SourceLine]):
        return self.tokenize(source)

    @classmethod
    def tokenize(cls, source: list[SourceLine]):
        for line in source:

            for rule in cls.RULES:

                token = rule(line)

                if token is not None:
                    yield token
                    break

        last_line = source[-1].number if source else 0

        yield Token(
            type=TokenType.EOF,
            span=Span(
                line=last_line + 1,
                column=1,
                end_line=last_line + 1,
                end_column=1,
            ),
        )
"""parser/lexer/lexer.py

Regras para identificação e transformação de lexemas em tokens pelo Lexer.
"""

from parser.lexer.rules import *
from parser.lexer.scanner import Scanner, SourceLine
from parser.lexer.token import Token, TokenType, Span

class Lexer:
    """Lexer para transformação de lexemas em tokens."""
    RULES = [
        MetadataRule(),
        HeadlineRule(),
        PlanningRule(),
        DrawerRule(),
        PropertyRule(),
    ]

    def __call__(self, source: list[SourceLine]):
        return self.tokenize(source);
    
    @classmethod
    def tokenize(cls, source: list[SourceLine]):
        for line in source:

            for rule in cls.RULES:

                token = rule(line)

                if token is not None:
                    yield token
                    break

            else:
                yield Token(
                    type=TokenType.TEXT,
                    value=line.text,
                    span=line_span(line),
                )
                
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

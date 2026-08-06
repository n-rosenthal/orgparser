"""parser/lexer/rules.py

Regras para identificação e transformação de lexemas em tokens pelo Lexer.
"""

from __future__ import annotations
from abc import ABC, abstractmethod

from parser.lexer.scanner import SourceLine
from parser.lexer.token import (
    Token, HeadlineData, PropertyData, DrawerData,
    Span, MetadataData, PlanningData,
)
from parser.lexer.token_type import TokenType

from parser.lexer.regex import *

def line_span(line: SourceLine) -> Span:
    """Retorna o span correspondente à linha inteira."""

    return Span(
        line=line.number,
        column=1,
        end_line=line.number,
        end_column=len(line.text) + 1,
    )


class LexerRule(ABC):
    """Classe base para regras léxicas."""
    priority: int = 100

    def __call__(self, line: SourceLine) -> Token | None:
        return self.match(line)

    @abstractmethod
    def match(self, line: SourceLine) -> Token | None:
        """Aplica uma regra léxica sobre uma linha."""
        raise NotImplementedError
    
class MetadataRule(LexerRule):
    def match(self, line: SourceLine) -> Token | None:
        """Aplica a regra léxica `Metadata` sobre uma linha."""
        #   se houver alguma propriedade do tipo '#+KEY: VALUE'
        if m := DOCUMENT_METADATA_RE.match(line.text):
            
            #   construa um token de metadata da propriedade
            return Token(
                #   tipo de token `METADATA`
                type=TokenType.DOCUMENT_METADATA,
                
                #   par (nome da propriedade, valor)
                value=MetadataData(
                    key=m.group("key"),
                    value=m.group("value"),
                ),
                
                #   span correspondente ao token (= linha inteira)
                span=line_span(line),
            )
        
        #   se nenhuma propriedade do tipo '#+KEY: VALUE' foi encontrada
        return None
    
class HeadlineRule(LexerRule):
    """Aplica a regra léxica `Headline` sobre uma linha."""
    def match(self, line: SourceLine) -> Token | None:
        #   se houver uma headline
        match = HEADLINE_RE.match(line.text)

        #   [se nenhuma headline foi encontrada]
        if match is None:
            return None

        #   inicializa lista de tags
        tags = []

        #   se houver tags, adiciona-las à lista
        if match.group("tags"):
            tags = [
                tag
                for tag in match.group("tags").split(":")
                if tag
            ]

        #   construa um token de headline
        return Token(
            #   tipo de token `HEADLINE`
            type=TokenType.HEADLINE,
            
            #   tupla (level, keyword, priority, title, tags)
            value=HeadlineData(
                level=len(match.group("stars")),
                keyword=match.group("keyword"),
                priority=match.group("priority"),
                title=match.group("title").rstrip(),
                tags=tags,
            ),
            span=line_span(line),
        )
        
class DrawerRule(LexerRule):

    def match(self, line: SourceLine):

        if DRAWER_END_RE.match(line.text):
            return Token(
                TokenType.DRAWER_END,
                span=line_span(line),
            )

        match = DRAWER_BEGIN_RE.match(line.text)

        if match is None:
            return None

        return Token(
            type=TokenType.DRAWER_BEGIN,
            value=DrawerData(
                name=match.group("name"),
            ),
            span=line_span(line),
        )
        
class PropertyRule(LexerRule):

    def match(self, line: SourceLine):

        match = PROPERTY_RE.match(line.text)

        if match is None:
            return None

        return Token(
            type=TokenType.PROPERTY,
            value=PropertyData(
                key=match.group("key"),
                value=match.group("value"),
            ),
            span=line_span(line),
        )
        
class TextRule(LexerRule):

    def match(self, line: SourceLine):

        return Token(
            type=TokenType.TEXT,
            value=line.text,
            span=line_span(line),
        )
        
class PlanningRule(LexerRule):
    def match(self, line: SourceLine) -> Token | None:

        if not PLANNING_RE.match(line.text):
            return None

        entries = {
            m.group("key"): m.group("value")
            for m in PLANNING_ENTRY_RE.finditer(line.text)
        }

        return Token(
            type=TokenType.PLANNING,
            value=PlanningData(entries=entries),
            span=line_span(line),
        )
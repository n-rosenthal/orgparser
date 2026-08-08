"""parser/parser/parser.py

Parser para transformar uma sequência de Tokens em uma AST (OrgDocument).
"""

__author__  = "n-rosenthal"
__version__ = "0.2"
__date__    = "2026-08-06"

from pathlib import Path

from parser.ast import (
    OrgDocument,
    OrgDrawer,
    OrgHeadline,
)
from parser.lexer.token_type import TokenType
from parser.parser.token_stream import TokenStream


class ParserError(Exception):
    """Erro durante o parsing."""


class Parser:
    """Parser de documentos Org."""

    def __init__(
        self,
        stream: TokenStream,
        path: Path | None = None,
    ):
        self.stream = stream

        self.document = OrgDocument(
            path=path or Path("<memory>")
        )

        #
        # Pilha de headlines abertas.
        #
        self.stack: list[OrgHeadline] = []

        #
        # Headline corrente.
        #
        self.current: OrgHeadline | None = None

    # ------------------------------------------------------------------
    # Factories
    # ------------------------------------------------------------------

    @classmethod
    def from_tokens(
        cls,
        tokens,
        path: Path | None = None,
    ) -> "Parser":
        return cls(
            TokenStream(tokens),
            path,
        )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @property
    def current_headline(self) -> OrgHeadline:

        if self.current is None:
            raise ParserError(
                "Operation requires an active headline."
            )

        return self.current

    # ------------------------------------------------------------------
    # Entry point
    # ------------------------------------------------------------------

    def parse(self) -> OrgDocument:

        while not self.stream.eof():

            token = self.stream.peek()

            if token is None:
                break

            match token.type:

                case TokenType.DOCUMENT_METADATA:
                    self.parse_metadata()

                case TokenType.HEADLINE:
                    self.parse_headline()

                case TokenType.PLANNING:
                    self.parse_planning()

                case TokenType.DRAWER_BEGIN:
                    self.parse_drawer()

                case TokenType.TEXT:
                    self.parse_text()

                case _:
                    #   Tokens ainda não modelados na AST (BLOCK_*,
                    #   LIST_ITEM, TABLE_ROW) são preservados como texto
                    #   bruto no corpo corrente, em vez de descartados
                    #   silenciosamente. Isso evita perda de conteúdo em
                    #   roundtrips até que a AST ganhe suporte nativo a
                    #   esses elementos.
                    self.parse_unmodeled()

        #
        # Fecha todas as headlines restantes.
        #
        eof = self.stream.peek()

        eof_line = (
            eof.span.line
            if eof is not None
            else 0
        )

        while self.stack:

            headline = self.stack.pop()

            if headline.line_end == 0:
                headline.line_end = eof_line

        return self.document

    # ------------------------------------------------------------------
    # Parsers
    # ------------------------------------------------------------------

    def parse_metadata(self) -> None:

        token = self.stream.expect(
            TokenType.DOCUMENT_METADATA
        )

        data = token.value

        self.document.metadata[
            data.key
        ] = data.value

    # ------------------------------------------------------------------

    def parse_headline(self) -> None:

        token = self.stream.expect(
            TokenType.HEADLINE
        )

        data = token.value

        headline = OrgHeadline(
            level=data.level,
            keyword=data.keyword,
            priority=data.priority,
            title=data.title,
            tags=list(data.tags),
            line_begin=token.span.line,
        )

        #
        # Fecha todas as headlines abertas com
        # nível maior ou igual ao da nova.
        #
        while (
            self.stack
            and
            self.stack[-1].level >= headline.level
        ):

            finished = self.stack.pop()

            if finished.line_end == 0:
                finished.line_end = (
                    token.span.line - 1
                )

        #
        # Descobre o pai.
        #
        if self.stack:

            parent = self.stack[-1]

            headline.parent = parent

            parent.children.append(headline)

        else:

            self.document.headlines.append(
                headline
            )

        self.stack.append(headline)

        self.current = headline

    # ------------------------------------------------------------------

    def parse_planning(self) -> None:

        if self.current is None:
            raise ParserError(
                "Planning line outside a headline."
            )

        token = self.stream.expect(
            TokenType.PLANNING
        )

        self.current.planning.update(token.value.entries)

    # ------------------------------------------------------------------

    def parse_drawer(self) -> None:

        begin = self.stream.expect(
            TokenType.DRAWER_BEGIN
        )

        drawer = OrgDrawer(
            name=begin.value.name.upper()
        )

        while (
            not self.stream.eof()
            and
            not self.stream.check(
                TokenType.DRAWER_END
            )
        ):

            #
            # Structured drawer entries
            # (e.g. :ID: foo)
            #
            if self.stream.check(
                TokenType.PROPERTY
            ):

                token = self.stream.next()

                data = token.value

                drawer.metadata[
                    data.key.upper()
                ] = data.value

                continue

            #
            # Raw textual content.
            #
            token = self.stream.next()

            if token.type is TokenType.TEXT:
                drawer.content.append(
                    token.value
                )

        self.stream.expect(
            TokenType.DRAWER_END
        )

        #
        # Drawer em nível de documento (antes da primeira headline) —
        # ex.: as propriedades de arquivo `:PROPERTIES:` — é anexado ao
        # documento, em vez de levantar erro.
        #
        if self.current is None:
            self.document.drawers.append(drawer)
            return

        self.current.drawers.append(
            drawer
        )

    # ------------------------------------------------------------------

    def parse_text(self) -> None:

        token = self.stream.expect(
            TokenType.TEXT
        )

        #
        # Texto antes da primeira headline.
        #
        if self.current is None:
            return

        #
        # Ignora linhas vazias.
        #
        if not token.value.strip():
            return

        self.current.body.append(
            token.value
        )

    # ------------------------------------------------------------------

    def parse_unmodeled(self) -> None:
        """
        Trata tokens ainda sem representação própria na AST (blocos,
        itens de lista, linhas de tabela): consome o token e, se houver
        uma headline corrente, anexa sua representação textual ao corpo,
        para não perder informação em um roundtrip.
        """

        token = self.stream.next()

        if self.current is None:
            return

        text = self._render_unmodeled(token)

        if text is not None:
            self.current.body.append(text)

    @staticmethod
    def _render_unmodeled(token) -> str | None:

        value = token.value

        if value is None:
            return None

        #   BlockData
        if hasattr(value, "name") and hasattr(value, "arguments"):
            prefix = "#+BEGIN_" if token.type is TokenType.BLOCK_BEGIN else "#+END_"
            suffix = f" {value.arguments}".rstrip() if getattr(value, "arguments", "") else ""
            return f"{prefix}{value.name}{suffix}"

        if token.type is TokenType.BLOCK_END and hasattr(value, "name"):
            return f"#+END_{value.name}"

        #   ListItemData
        if hasattr(value, "bullet") and hasattr(value, "content"):
            checkbox = f"[{value.checkbox}] " if value.checkbox else ""
            indent = " " * value.indent
            return f"{indent}{value.bullet} {checkbox}{value.content}"

        #   TableRowData
        if hasattr(value, "cells"):
            if value.is_separator:
                return value.raw or ("|" + "-" * 3 + "|")
            return "| " + " | ".join(value.cells) + " |"

        return str(value)
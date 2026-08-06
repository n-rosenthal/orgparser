"""parser/parser/token_stream.py

Stream de tokens com lookahead de 1, usado pelo `Parser`.
"""

from __future__ import annotations

from parser.lexer.token import Token
from parser.lexer.token_type import TokenType


class TokenStreamError(Exception):
    """Erro de leitura sobre o stream de tokens."""


class TokenStream:
    """
    Encapsula uma lista de `Token` e fornece as operações que o `Parser`
    precisa: `peek`, `next`, `check`, `expect` e `eof`.
    """

    __slots__ = ("_tokens", "_pos")

    def __init__(self, tokens: list[Token]):
        self._tokens = tokens
        self._pos = 0

    # ------------------------------------------------------------------

    def eof(self) -> bool:
        token = self.peek()
        return token is None or token.type is TokenType.EOF

    def peek(self) -> Token | None:
        if self._pos >= len(self._tokens):
            return None
        return self._tokens[self._pos]

    def next(self) -> Token:
        token = self.peek()

        if token is None:
            raise TokenStreamError("Unexpected end of token stream.")

        self._pos += 1
        return token

    def check(self, type_: TokenType) -> bool:
        token = self.peek()
        return token is not None and token.type is type_

    def expect(self, type_: TokenType) -> Token:
        token = self.peek()

        if token is None or token.type is not type_:
            found = token.type.name if token is not None else "EOF"
            raise TokenStreamError(
                f"Expected token {type_.name}, found {found} "
                f"(at {token.span if token else 'end of stream'})."
            )

        return self.next()
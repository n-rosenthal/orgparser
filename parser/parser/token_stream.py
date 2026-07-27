from __future__ import annotations

from collections.abc import Iterable, Iterator

from parser.lexer.token import Token
from parser.lexer.token_type import TokenType

class ParserError(Exception):
    pass

class TokenStream:
    """Fluxo de tokens consumido pelo parser."""

    def __init__(self, tokens: Iterable[Token]):
        self._iterator: Iterator[Token] = iter(tokens)
        self._current: Token | None = None

        self._advance()

    def _advance(self) -> None:
        """Lê o próximo token do iterador."""

        try:
            self._current = next(self._iterator)
        except StopIteration:
            self._current = None
            
    def peek(self) -> Token | None:
        """Retorna o token corrente sem consumi-lo."""

        return self._current
    
    def next(self) -> Token:
        """Consome e retorna o token corrente."""

        if self._current is None:
            raise StopIteration

        token = self._current

        self._advance()

        return token
    
    def eof(self) -> bool:
        return (
            self._current is None
            or self._current.type is TokenType.EOF
        )
        
    def check(self, token_type: TokenType) -> bool:
        """Retorna True se o token corrente possuir determinado tipo."""

        return (
            self._current is not None
            and self._current.type is token_type
        )
        
    def match(self, token_type: TokenType) -> Token | None:
        """Consome o token se ele possuir o tipo indicado."""

        if self.check(token_type):
            return self.next()

        return None
    
    def expect(self, token_type: TokenType) -> Token:
        """Consome um token obrigatório."""

        token = self.peek()

        if token is None:
            raise ParserError(
                f"Expected {token_type.name}, got EOF."
            )

        if token.type is not token_type:
            raise ParserError(
                f"Expected {token_type.name}, got {token.type.name}."
            )

        return self.next()
    
    def lookahead(self, n: int) -> Token | None:
        """Retorna o token n posicoes a frente."""

        for _ in range(n):
            self._advance()

        return self._current;
    
    def __iter__(self):
        return self

    def __next__(self):
        if self.eof():
            raise StopIteration

        return self.next()
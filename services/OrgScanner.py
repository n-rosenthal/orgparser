"""services/OrgScanner.py

scan org-mode files and apply =actions= over them.

@date: 2026-08-05
"""

__version__ = "0.2"
__author__  = "n-rosenthal"


from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path

from parser.ast import OrgElement, OrgDocument
from parser.parser.parser import Parser
from parser.lexer.token import Token
from parser.lexer.token_type import TokenType
from parser.lexer.lexer import Lexer
from parser.lexer.scanner import Scanner, SourceLine


class OrgScanner:
    """
    Scanner genérico para arquivos org-mode.
    """
    @classmethod
    def scan(cls, dir: Path) -> list[Path]:
        """
        Escaneia um diretório recursivamente por arquivos org-mode (`*.org`)
        """
        #   check if `dir` is a directory
        if not dir.is_dir():
            raise ValueError(f"[ERROR::OrgScanner::scan] {dir} não é um diretório")

        files: list[Path] = []
        for item in dir.rglob("*.org"):
            if item.is_file():
                files.append(item)
        return files


class JobType(Enum):
    """
    Enumeração de tipos de trabalho para o `Worker`.
    """
    SOURCE  = auto()
    LEX     = auto()
    PARSE   = auto()
    WRITE   = auto()
    DIFF    = auto()


class JobStatus(Enum):
    """
    Enumeração de status de trabalho para o `Worker`.
    """
    PENDING     = auto()
    IN_PROGRESS = auto()
    COMPLETED   = auto()
    FAILED      = auto()


@dataclass
class Job:
    """
    Representa um trabalho a ser realizado pelo `Worker`.
    """
    type:   JobType
    file:   Path
    status: JobStatus   = JobStatus.PENDING
    error:  str | None  = None


class Worker:
    """
    Worker genérico para aplicar ações sobre arquivos org-mode.

    Todos os métodos são `classmethod`: `Worker` nunca precisa ser
    instanciado, o pipeline inteiro (`source -> lex -> parse`) é acessível
    de forma uniforme via `Worker.<step>(...)`.
    """

    @classmethod
    def source(cls, file: Path) -> list[SourceLine]:
        """
        Lê um arquivo org-mode e retorna uma lista de `SourceLine` para análise.
        """
        try:
            source: list[SourceLine] = list(Scanner.from_file(file))
        except Exception as e:
            raise ValueError(f"[ERROR::Worker::source] Não foi possível ler o arquivo {file}: {e}")

        if len(source) == 0 or all(line.text.strip() == "" for line in source):
            raise ValueError(f"[ERROR::Worker::source] O arquivo {file} está vazio.")

        return source

    @classmethod
    def lex(cls, source: list[SourceLine]) -> list[Token]:
        """
        Aplica análise léxica sobre uma lista de `SourceLine` e retorna uma lista de `Token`.
        """
        tokens: list[Token] = list(Lexer.tokenize(source))

        if len(tokens) == 0 or all(token.type == TokenType.EOF for token in tokens):
            raise ValueError(f"[ERROR::Worker::lex] Nenhum token foi gerado a partir do source.")

        return tokens

    @classmethod
    def parse(cls, tokens: list[Token], path: Path | None = None) -> OrgDocument:
        """
        Aplica análise sintática sobre uma lista de `Token` e retorna uma árvore de elementos org-mode.
        """
        if len(tokens) == 0 or all(token.type == TokenType.EOF for token in tokens):
            raise ValueError(f"[ERROR::Worker::parse] Nenhum token foi fornecido para parsing.")

        parser: Parser        = Parser.from_tokens(tokens, path=path)
        document: OrgDocument = parser.parse()
        return document

    @classmethod
    def process(cls, file: Path) -> OrgDocument:
        """
        Pipeline completo `source -> lex -> parse` para um único arquivo.
        """
        source = cls.source(file)
        tokens = cls.lex(source)
        return cls.parse(tokens, path=file)

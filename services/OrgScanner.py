"""services/OrgScanner.py

scan org-mode files and apply =actions= over them.

@date: 2026-08-05
"""

__version__ = "0.1"
__author__  = "n-rosenthal"


from collections.abc import Iterator
from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path
from abc import ABC, abstractmethod

from parser.ast import OrgElement
from parser.parser.parser import Parser, OrgDocument, OrgHeadline, OrgDrawer
from parser.lexer.token import Token, TokenType
from parser.lexer.lexer import Lexer, SourceLine, Scanner

class OrgScanner(ABC):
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
    
class Worker(ABC):
    """
    Worker genérico para aplicar ações sobre arquivos org-mode.
    """
    @classmethod
    def source(cls, file: Path) -> list[SourceLine]:
        """
        Lê um arquivo org-mode e retorna uma lista de `SourceLine` para análise.
        """
        try:
            with file.open("r", encoding="utf-8") as f:
                content = f.readlines()
        except Exception as e:
            raise ValueError(f"[ERROR::Worker::source] Não foi possível ler o arquivo {file}: {e}")

        #   Scans text and produces a list of SourceLine objects        
        source: list[SourceLine] = list(Scanner.from_text("".join(content)))
        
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
    
    @abstractmethod
    def parse(self, tokens: list[Token]) -> OrgElement:
        """
        Aplica análise sintática sobre uma lista de `Token` e retorna uma árvore de elementos org-mode.
        """
        #   Verifies if `tokens` is the empty list
        if len(tokens) == 0 or all(token.type == TokenType.EOF for token in tokens):
            raise ValueError(f"[ERROR::Worker::parse] Nenhum token foi fornecido para parsing.")
        
        parser: Parser          = Parser.from_tokens(tokens)
        document: OrgDocument   = parser.document
        return document

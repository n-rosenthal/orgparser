"""parser/lexer/scanner.py

Scanner para documentos ~.org~.
"""

__author__  = "n-rosenthal"
__version__ = "0.2"
__date__    = "2026-08-06"

from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

from parser.lexer.exceptions import IllegalFileException


@dataclass(slots=True)
class SourceLine:
    """Representa uma linha no documento-fonte (~.org~) de entrada."""
    #   número da linha
    number: int

    #   texto da linha (preserva indentação; apenas o terminador é removido)
    text: str


class Scanner:
    """Scanner para documentos ~.org~."""

    @classmethod
    def from_text(cls, text: str) -> Iterator[SourceLine]:
        """Dado o conteúdo de um documento ~.org~, produz um iterador sobre linhas do documento, se o documento for bem formado.

        NOTA: diferente de uma versão anterior, esta implementação **não**
        remove espaços à esquerda de cada linha. Isso é necessário para que
        conteúdo indentado (blocos `#+BEGIN_SRC`, itens de lista aninhados)
        seja preservado corretamente por regras que dependem de indentação
        (ex.: `ListItemRule`). Apenas o terminador de linha (`\\r`) é removido.

        Args:
            text (str): Conteúdo de um documento ~.org~

        Yields:
            Iterator[SourceLine]: Iterador sobre as linhas do documento

        Raises:
            IllegalFileException: Se o documento for a string vazia.
        """
        if len(text) == 0:
            raise IllegalFileException(
                file="",
                message="[parser::lexer::Scanner::from_text] file is empty",
            )

        for number, line in enumerate(text.split("\n"), start=1):
            yield SourceLine(number, line.rstrip("\r"))

    @classmethod
    def from_file(cls, path: Path) -> Iterator[SourceLine]:
        """Dado um caminho para um documento ~.org~, retorna um iterador sobre as linhas do documento."""
        try:
            if not path.is_file():
                raise IllegalFileException(
                    file=str(path),
                    message=f"[parser::lexer::Scanner::from_file] `{path}` is not a file",
                )

            with path.open() as file:
                if file.readable():
                    file.seek(0)
                else:
                    raise IllegalFileException(
                        file=str(path),
                        message=f"[parser::lexer::Scanner::from_file] arquivo `{path}` without read permission",
                    )

                content = file.read()

            return cls.from_text(content)

        except FileNotFoundError as error:
            raise IllegalFileException(
                file=str(path),
                message=f"[parser::lexer::Scanner::from_file] file `{path}` does not exist: {error.strerror}",
            )

        except PermissionError as error:
            raise IllegalFileException(
                file=str(path),
                message=f"[parser::lexer::Scanner::from_file] arquivo `{path}` without read permission: {error.strerror}",
            )
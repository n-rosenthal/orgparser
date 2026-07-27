from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

from parser.lexer.exceptions import IllegalFileException

@dataclass(slots=True)
class SourceLine:
    """Representa uma linha no documento-fonte (~.org~) de entrada."""
    #   número da linha
    number: int
    
    #   texto da linha
    text: str


class Scanner:
    """Scanner para documentos ~.org~."""
    @classmethod
    def from_text(cls, text: str) -> Iterator[SourceLine]:
        """Dado o conteúdo de um documento ~.org~, produz um iterador sobre linhas do documento, se o documento for bem formado.

        Args:
            text (str): Conteúdo de um documento ~.org~

        Yields:
            Iterator[SourceLine]: Iterador sobre as linhas do documento
        
        Raises:
            IllegalFileException: Se o documento (1.) for a string vazia; (2.) ?
        """
        if len(text) == 0:
            raise IllegalFileException(file="",
                                    message=f"[parser::lexer::Scanner::from_text] file is empty")
        
        for number, line in enumerate(text.split('\n'), start=1):
            yield SourceLine(number, line.strip())
            
    @classmethod
    def from_file(cls, path: Path) -> Iterator[SourceLine]:
        """Dado um caminho para um documento ~.org~, retorna um iterador sobre as linhas do documento."""
        try:
            if not path.is_file():
                raise IllegalFileException(file=str(path),
                                        message=f"[parser::lexer::Scanner::from_file] `{path}` is not a file")            
            
            with path.open() as file:
                if file.readable():
                    file.seek(0)
                else:
                    raise IllegalFileException(file=str(path),
                                            message=f"[parser::lexer::Scanner::from_file] arquivo `{path}` without read permission")
                
                return cls.from_text(file.read())
                
        except FileNotFoundError as error:
            raise IllegalFileException(file=str(path),
                                    message=f"[parser::lexer::Scanner::from_file] file `{path}` does not exist: {error.strerror}")
            
        except PermissionError as error:
            raise IllegalFileException(file=str(path),
                                    message=f"[parser::lexer::Scanner::from_file] arquivo `{path}` without read permission: {error.strerror}")
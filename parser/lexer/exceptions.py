"""Definições de exceções para o módulo `parser.lexer`."""

class LexerException(Exception):
    """Exceção geral para o módulo `parser.lexer`."""
    pass

class ScannerException(Exception):
    """Exceções produzidas pelo scanner."""
    pass

class IllegalFileException(ScannerException):
    """Exceção para arquivos ilegais. `IllegalFileException` ocorre se
        1. o caminho do arquivo passado ao Scanner for a string vazia;
        2. o caminho do arquivo passado ao Scanner for nulo;
        3. o arquivo é vazio;
        4. o arquivo não pode ser aberto;
        5. o arquivo não pode ser fechado;
        6. o arquivo não pode ser lido;
        7. o arquivo não pode ser escrito;"""
    def __init__(self, file: str, message: str):
        self.file = file
        
        super().__init__(file)
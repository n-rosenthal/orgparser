"""services/authoring.py

Helpers genéricos para criação sob demanda de `OrgDocument`/`OrgHeadline`
e para carregar-modificar-salvar arquivos `.org` existentes.

Este módulo não conhece nada sobre "diário" — essa é uma política
específica implementada em `services/journal.py`, construída sobre estas
primitivas. Qualquer outro gerador de conteúdo (ex.: notas de reunião,
entradas de leitura, ZID/TID) pode reutilizar o mesmo alicerce.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from parser.ast import OrgDocument, OrgHeadline
from parser.writer import Writer
from parser.lexer.scanner import Scanner
from parser.lexer.lexer import Lexer
from parser.parser.parser import Parser


def load_document(path: Path) -> OrgDocument:
    """Faz o parsing completo (source -> lex -> parse) de um arquivo `.org`."""
    source = list(Scanner.from_file(path))
    tokens = list(Lexer.tokenize(source))
    return Parser.from_tokens(tokens, path=path).parse()


def load_or_new(path: Path, title: str | None = None) -> OrgDocument:
    """
    Carrega `path` se ele existir; caso contrário, retorna um `OrgDocument`
    novo e vazio (ainda não salvo em disco) com `#+TITLE:` opcional.
    """
    if path.exists():
        return load_document(path)

    document = OrgDocument(path=path)

    if title is not None:
        document.metadata["TITLE"] = title

    return document


def save_document(document: OrgDocument, writer: Writer | None = None) -> Path:
    """Serializa e grava `document` em `document.path`, criando diretórios pais."""
    document.path.parent.mkdir(parents=True, exist_ok=True)
    (writer or Writer()).save(document)
    return document.path


def new_headline(
    title: str,
    level: int = 1,
    keyword: str | None = None,
    priority: str | None = None,
    tags: list[str] | None = None,
    body: list[str] | None = None,
    org_id: str | None = None,
    created: datetime | None = None,
) -> OrgHeadline:
    """
    Constrói uma `OrgHeadline` solta (sem pai), pronta para ser anexada a
    um documento ou a outra headline. Se `org_id` for fornecido, é gravado
    como `:ID:` em um drawer `:PROPERTIES:`; se `created` for fornecido,
    grava também `:CREATED:` no mesmo drawer.
    """
    headline = OrgHeadline(
        level=level,
        keyword=keyword,
        priority=priority,
        title=title,
        tags=list(tags or []),
        body=list(body or []),
    )

    if org_id is not None or created is not None:
        drawer = headline.ensure_drawer("PROPERTIES")

        if org_id is not None:
            drawer.metadata["ID"] = org_id

        if created is not None:
            drawer.metadata["CREATED"] = f"<{created:%Y-%m-%d %a %H:%M}>"

    return headline


def append_headline(
    parent: OrgDocument | OrgHeadline,
    headline: OrgHeadline,
) -> OrgHeadline:
    """
    Anexa `headline` como filha de `parent` (um `OrgDocument`, tornando-a
    top-level, ou uma `OrgHeadline`, tornando-a subseção), mantendo os
    ponteiros de `parent`/`children` consistentes.
    """
    if isinstance(parent, OrgDocument):
        parent.headlines.append(headline)
        return headline

    headline.parent = parent
    parent.children.append(headline)
    return headline

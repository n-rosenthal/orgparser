"""services/journal.py

Criação sob demanda de arquivos e entradas de diário, seguindo as
convenções do ecossistema Emacs/org-roam do usuário (`ego-journal.el`):

    - ZID (Zettelkasten ID) no formato `%Y%m%d%H%M`
    - tag `:journal:` (e `FILETAGS: :ego:` a nível de arquivo)
    - um arquivo `.org` por dia, nomeado `YYYY-MM-DD.org`

Construído sobre `services.authoring` — se amanhã você quiser um segundo
gerador (ex.: notas de reunião, entradas de leitura), a mesma base serve.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from parser.ast import OrgDocument, OrgHeadline
from parser.writer import Writer

from services.authoring import (
    load_or_new,
    save_document,
    new_headline,
    append_headline,
)


ZID_FORMAT  = "%Y%m%d%H%M"
FILE_TAG    = "ego"
ENTRY_TAG   = "journal"


def zid(moment: datetime | None = None) -> str:
    """Gera um Zettelkasten ID no formato `%Y%m%d%H%M`."""
    return (moment or datetime.now()).strftime(ZID_FORMAT)


@dataclass
class JournalService:
    """Serviço de alto nível para escrita de diário sobre um vault org-roam."""

    vault_path: Path
    journal_dir: str = "journal"
    writer: Writer = field(default_factory=Writer)

    # ------------------------------------------------------------------
    # Paths
    # ------------------------------------------------------------------

    def path_for(self, date: datetime | None = None) -> Path:
        date = date or datetime.now()
        return self.vault_path / self.journal_dir / f"{date:%Y-%m-%d}.org"

    # ------------------------------------------------------------------
    # File-level operations
    # ------------------------------------------------------------------

    def load_or_create(self, date: datetime | None = None) -> OrgDocument:
        """
        Carrega o documento de diário do dia, ou cria um novo `OrgDocument`
        em memória (ainda não salvo) com metadata inicial, se o arquivo
        ainda não existir.
        """
        date = date or datetime.now()
        path = self.path_for(date)

        document = load_or_new(path, title=f"Diário — {date:%Y-%m-%d}")

        document.metadata.setdefault("FILETAGS", f":{FILE_TAG}:")

        return document

    def save(self, document: OrgDocument) -> Path:
        return save_document(document, self.writer)

    # ------------------------------------------------------------------
    # Entry-level operations
    # ------------------------------------------------------------------

    def new_entry(
        self,
        title: str,
        body: list[str] | None = None,
        tags: list[str] | None = None,
        keyword: str | None = None,
        moment: datetime | None = None,
    ) -> OrgHeadline:
        """
        Constrói (sem anexar a nenhum documento ainda) uma nova entrada de
        diário — headline de nível 1, com ZID como `:ID:` e tag `:journal:`.
        """
        moment = moment or datetime.now()

        entry_tags = [ENTRY_TAG]
        entry_tags.extend(t for t in (tags or []) if t not in entry_tags)

        return new_headline(
            title=title,
            level=1,
            keyword=keyword,
            tags=entry_tags,
            body=body,
            org_id=zid(moment),
            created=moment,
        )

    def append_entry(
        self,
        title: str,
        body: list[str] | None = None,
        tags: list[str] | None = None,
        keyword: str | None = None,
        date: datetime | None = None,
    ) -> tuple[OrgDocument, OrgHeadline]:
        """
        Ponto de entrada principal: carrega (ou cria) o diário do dia,
        anexa uma nova entrada, salva em disco e retorna
        `(documento, entrada)`.
        """
        date = date or datetime.now()

        document = self.load_or_create(date)
        headline = self.new_entry(title, body, tags, keyword, moment=date)

        append_headline(document, headline)

        self.save(document)

        return document, headline

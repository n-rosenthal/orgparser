"""services/store.py

Persistência de `OrgDocument`/`OrgHeadline` em SQLite, para consulta
posterior (ex.: dashboards, sincronização com o sistema TID, busca por
tag/ID/keyword sem precisar reparsear o vault inteiro).

Estratégia de escrita: "replace on write" por documento — ao invés de
tentar fazer diff estrutural (headline movida, reordenada, etc.), toda
chamada a `store_document` apaga e reinsere as linhas daquele `path`
dentro de uma transação. Simples, correto, e rápido o bastante para um
vault de porte pessoal. Para sincronização incremental (evitar reescrever
documentos que não mudaram), veja `changed_headlines`, que compara hashes
de conteúdo por headline.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
from pathlib import Path

from parser.ast import OrgDocument, OrgHeadline


SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
    path        TEXT PRIMARY KEY,
    title       TEXT,
    metadata    TEXT NOT NULL DEFAULT '{}',
    updated_at  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS headlines (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    doc_path      TEXT NOT NULL REFERENCES documents(path) ON DELETE CASCADE,
    parent_id     INTEGER REFERENCES headlines(id) ON DELETE CASCADE,
    org_id        TEXT,
    custom_id     TEXT,
    level         INTEGER NOT NULL,
    keyword       TEXT,
    priority      TEXT,
    title         TEXT NOT NULL,
    tags          TEXT NOT NULL DEFAULT '[]',
    planning      TEXT NOT NULL DEFAULT '{}',
    properties    TEXT NOT NULL DEFAULT '{}',
    body          TEXT NOT NULL DEFAULT '',
    line_begin    INTEGER,
    line_end      INTEGER,
    content_hash  TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_headlines_doc     ON headlines(doc_path);
CREATE INDEX IF NOT EXISTS idx_headlines_org_id  ON headlines(org_id);
CREATE INDEX IF NOT EXISTS idx_headlines_keyword ON headlines(keyword);
"""


def content_hash(headline: OrgHeadline) -> str:
    """
    Hash de conteúdo de uma headline (título, planning, drawers, corpo,
    filhos — via `dump()`), usado para detecção de mudanças. Mesma ideia
    do campo `content-hash` do sistema TID.
    """
    payload = headline.dump()
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class Store:
    """Camada de persistência para documentos Org em SQLite."""

    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON;")
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def __enter__(self) -> "Store":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    # ------------------------------------------------------------------
    # Writes
    # ------------------------------------------------------------------

    def store_document(self, document: OrgDocument) -> None:
        """
        Substitui, dentro de uma transação, todas as linhas relativas a
        `document.path` pelo estado atual do documento em memória.
        """
        path = str(document.path)

        with self.conn:
            self.conn.execute(
                "DELETE FROM documents WHERE path = ?", (path,)
            )
            self.conn.execute(
                """
                INSERT INTO documents (path, title, metadata, updated_at)
                VALUES (?, ?, ?, datetime('now'))
                """,
                (
                    path,
                    document.metadata.get("TITLE"),
                    json.dumps(document.metadata, ensure_ascii=False),
                ),
            )

            for headline in document.headlines:
                self._insert_headline(path, headline, parent_id=None)

    def _insert_headline(
        self,
        doc_path: str,
        headline: OrgHeadline,
        parent_id: int | None,
    ) -> int:

        cursor = self.conn.execute(
            """
            INSERT INTO headlines (
                doc_path, parent_id, org_id, custom_id, level, keyword,
                priority, title, tags, planning, properties, body,
                line_begin, line_end, content_hash
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                doc_path,
                parent_id,
                headline.id,
                headline.custom_id,
                headline.level,
                headline.keyword,
                headline.priority,
                headline.title,
                json.dumps(headline.tags, ensure_ascii=False),
                json.dumps(headline.planning, ensure_ascii=False),
                json.dumps(headline.properties, ensure_ascii=False),
                "\n".join(headline.body),
                headline.line_begin,
                headline.line_end,
                content_hash(headline),
            ),
        )

        new_id = cursor.lastrowid

        for child in headline.children:
            self._insert_headline(doc_path, child, parent_id=new_id)

        return new_id

    def delete_document(self, path: Path) -> None:
        with self.conn:
            self.conn.execute(
                "DELETE FROM documents WHERE path = ?", (str(path),)
            )

    # ------------------------------------------------------------------
    # Reads
    # ------------------------------------------------------------------

    def find_by_org_id(self, org_id: str) -> sqlite3.Row | None:
        cur = self.conn.execute(
            "SELECT * FROM headlines WHERE org_id = ? LIMIT 1", (org_id,)
        )
        return cur.fetchone()

    def find_by_keyword(self, keyword: str) -> list[sqlite3.Row]:
        cur = self.conn.execute(
            "SELECT * FROM headlines WHERE keyword = ?", (keyword,)
        )
        return cur.fetchall()

    def find_by_tag(self, tag: str) -> list[sqlite3.Row]:
        """
        Filtra por tag em Python (tags são armazenadas como JSON) — modelo
        aceitável para um vault de porte pessoal; para vaults muito grandes,
        considere uma tabela `headline_tags` normalizada (m:n) em vez de
        JSON, com índice sobre `tag`.
        """
        cur = self.conn.execute("SELECT * FROM headlines")
        return [
            row for row in cur.fetchall()
            if tag in json.loads(row["tags"])
        ]

    def changed_headlines(
        self,
        doc_path: Path,
        current: dict[str, str],
    ) -> list[str]:
        """
        Dado um mapeamento {org_id: content_hash} do estado atual em
        memória, retorna os `org_id` cujo hash divergiu do armazenado (ou
        que são novos) — para sincronização incremental estilo TID, sem
        reescrever documentos inalterados.
        """
        cur = self.conn.execute(
            "SELECT org_id, content_hash FROM headlines WHERE doc_path = ?",
            (str(doc_path),),
        )
        stored = {
            row["org_id"]: row["content_hash"]
            for row in cur.fetchall()
            if row["org_id"]
        }

        return [
            org_id
            for org_id, h in current.items()
            if stored.get(org_id) != h
        ]

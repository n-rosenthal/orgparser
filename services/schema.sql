-- =========================================================================
-- schema.sql
--
-- Schema SQLite para persistir os elementos da AST em `parser/ast.py`:
--
--     OrgDocument  -> documents (+ drawers em nível de documento)
--     OrgHeadline  -> headlines (+ tags, planning)  (árvore via parent_id)
--     OrgDrawer    -> drawers (+ metadata, content)
--
-- Design notes
-- ------------
-- * Relações *-to-many* sensíveis à ordem (`tags`, `drawers`, `planning`,
--   corpo de um drawer) são normalizadas com uma coluna `position` (ordem
--   no contêiner original) para permitir reconstrução fiel da AST.
-- * `OrgHeadline.body` é armazenado como uma única coluna TEXT (linhas
--   unidas com "\n"); os corpos são grandes, raramente consultados linha a
--   linha, e a ordem já está preservada no separador.  Vale a pena manter
--   texto simples aqui.
-- * `OrgDrawer` pertence a um `OrgDocument` (drawers antes da primeira
--   headline) OU a um `OrgHeadline` — nunca a ambos.  Isso é garantido
--   pela constraint CHECK em `drawers`.
-- * `OrgDocument.metadata` (dict[str,str]) e `OrgHeadline.planning`
--   (dict[str,str]) aceitam JSON na coluna de texto; planning é normalizado
--   porque é consultado (ex.: listar deadlines).  Metadata de documento é
--   raramente consultado chave a chave, então fica como JSON.
-- * Chaves estrangeiras são habilitadas por conexão
--   (`PRAGMA foreign_keys = ON;`), não aqui.
-- =========================================================================

-- -------------------------------------------------------------------------
-- documents
-- -------------------------------------------------------------------------
-- Corresponde a `OrgDocument`.  `metadata` é o `OrgDocument.metadata`
-- (dict[str, str]) serializado como JSON.
CREATE TABLE IF NOT EXISTS documents (
    path        TEXT PRIMARY KEY,                -- OrgDocument.path
    title       TEXT,                            -- conveniência: metadata["TITLE"]
    metadata    TEXT NOT NULL DEFAULT '{}',      -- JSON dict[str,str]
    created_at  TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

-- -------------------------------------------------------------------------
-- headlines
-- -------------------------------------------------------------------------
-- Corresponde a `OrgHeadline`.  A hierarquia pai/filho é expressa pela
-- auto-referência `parent_id`; `position` preserva a ordem entre irmãos.
--
-- Colunas `drawers`, `children`, `tags`, `planning` de `OrgHeadline`
-- vivem em tabelas filhas (abaixo).
CREATE TABLE IF NOT EXISTS headlines (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    doc_path     TEXT NOT NULL
                 REFERENCES documents(path) ON DELETE CASCADE,
    parent_id    INTEGER
                 REFERENCES headlines(id) ON DELETE CASCADE,
    level        INTEGER NOT NULL,               -- OrgHeadline.level
    keyword      TEXT,                           -- OrgHeadline.keyword (TODO/SOM)
    priority     TEXT,                           -- OrgHeadline.priority ([#A])
    title        TEXT NOT NULL,                  -- OrgHeadline.title
    body         TEXT NOT NULL DEFAULT '',       -- "\n".join(OrgHeadline.body)
    line_begin   INTEGER,                        -- OrgHeadline.line_begin
    line_end     INTEGER,                        -- OrgHeadline.line_end
    position     INTEGER NOT NULL DEFAULT 0,     -- ordem entre irmãos
    content_hash TEXT NOT NULL                   -- sha256(headline.dump())
);

CREATE INDEX IF NOT EXISTS idx_headlines_doc     ON headlines(doc_path);
CREATE INDEX IF NOT EXISTS idx_headlines_parent  ON headlines(parent_id);
CREATE INDEX IF NOT EXISTS idx_headlines_keyword ON headlines(keyword);

-- -------------------------------------------------------------------------
-- headline_tags
-- -------------------------------------------------------------------------
-- m:n normalizada para `OrgHeadline.tags` (list[str]).  `position`
-- preserva a ordem original das tags.
CREATE TABLE IF NOT EXISTS headline_tags (
    headline_id INTEGER NOT NULL
                REFERENCES headlines(id) ON DELETE CASCADE,
    tag         TEXT NOT NULL,
    position    INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (headline_id, tag)
);

CREATE INDEX IF NOT EXISTS idx_headline_tags_tag ON headline_tags(tag);

-- -------------------------------------------------------------------------
-- headline_planning
-- -------------------------------------------------------------------------
-- kv normalizada para `OrgHeadline.planning` (dict[str, str]) — ex.:
-- `SCHEDULED`, `DEADLINE`, `CLOSED`.
CREATE TABLE IF NOT EXISTS headline_planning (
    headline_id INTEGER NOT NULL
                REFERENCES headlines(id) ON DELETE CASCADE,
    key         TEXT NOT NULL,                   -- "SCHEDULED", "DEADLINE", ...
    value       TEXT NOT NULL,                   -- "<2026-08-08 Wed ...>"
    position    INTEGER NOT NULL DEFAULT 0,      -- ordem de inserção
    PRIMARY KEY (headline_id, key)
);

-- -------------------------------------------------------------------------
-- drawers
-- -------------------------------------------------------------------------
-- Corresponde a `OrgDrawer`.  Owner polimórfico: um drawer pertence a um
-- documento (drawers antes da primeira headline) OU a uma headline —
-- exatamente um dos FKs é não-NULO (garantido pelo CHECK).
CREATE TABLE IF NOT EXISTS drawers (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    doc_path    TEXT
                REFERENCES documents(path) ON DELETE CASCADE,
    headline_id INTEGER
                REFERENCES headlines(id) ON DELETE CASCADE,
    name        TEXT NOT NULL,                   -- OrgDrawer.name (maiúsculo)
    position    INTEGER NOT NULL DEFAULT 0,      -- ordem dentro de owner.drawers
    CHECK (
        (doc_path     IS NOT NULL AND headline_id IS NULL)
        OR
        (doc_path     IS NULL     AND headline_id IS NOT NULL)
    )
);

CREATE INDEX IF NOT EXISTS idx_drawers_doc      ON drawers(doc_path);
CREATE INDEX IF NOT EXISTS idx_drawers_headline ON drawers(headline_id);

-- -------------------------------------------------------------------------
-- drawer_metadata
-- -------------------------------------------------------------------------
-- kv normalizada para `OrgDrawer.metadata` (drawers estruturados como
-- `:PROPERTIES:`).  `position` preserva a ordem de inserção.
CREATE TABLE IF NOT EXISTS drawer_metadata (
    drawer_id INTEGER NOT NULL
              REFERENCES drawers(id) ON DELETE CASCADE,
    key       TEXT NOT NULL,
    value     TEXT NOT NULL,
    position  INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (drawer_id, key)
);

-- -------------------------------------------------------------------------
-- drawer_content
-- -------------------------------------------------------------------------
-- Linhas de texto de `OrgDrawer.content` (LOGBOOK, RESULTS, CUSTOM...).
-- `line_index` é 0-based e preserva a ordem das linhas.
CREATE TABLE IF NOT EXISTS drawer_content (
    drawer_id  INTEGER NOT NULL
               REFERENCES drawers(id) ON DELETE CASCADE,
    line_index INTEGER NOT NULL,                 -- 0-based, ordem das linhas
    line       TEXT NOT NULL,
    PRIMARY KEY (drawer_id, line_index)
);

-- =========================================================================
-- Views de conveniência
-- =========================================================================

-- tags agregadas por headline (JSON), útil para reconstrução da AST
CREATE VIEW IF NOT EXISTS v_headline_tags AS
SELECT
    h.id AS headline_id,
    COALESCE(
        json_group_array(ht.tag),
        json_array()
    ) AS tags
FROM headlines h
LEFT JOIN headline_tags ht ON ht.headline_id = h.id
GROUP BY h.id;

-- planning agregado por headline (JSON objeto), útil para reconstrução
CREATE VIEW IF NOT EXISTS v_headline_planning AS
SELECT
    h.id AS headline_id,
    COALESCE(
        json_group_object(hp.key, hp.value),
        json_object()
    ) AS planning
FROM headlines h
LEFT JOIN headline_planning hp ON hp.headline_id = h.id
GROUP BY h.id;

-- drawers (sem conteúdo) de uma headline ou documento
CREATE VIEW IF NOT EXISTS v_drawers AS
SELECT
    d.id,
    d.doc_path,
    d.headline_id,
    d.name,
    d.position
FROM drawers d;
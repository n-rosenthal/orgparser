"""main.py

Pipeline de linha de comando para o `orgparser`: varre um vault org-roam,
processa cada arquivo (`source -> lex -> parse` via `Worker`), persiste o
resultado em SQLite (`services.store.Store`) e registra uma entrada de
diário resumindo a execução (`services.journal.JournalService`).

Uso:
    python main.py
    python main.py --vault /home/nrdc/org/roam/vault --limit 5
    python main.py --no-journal
"""

from __future__ import annotations

__author__  = 'n-rosenthal'
__version__ = '0.2'
__date__    = '2026-08-06'm ,,k

import argparse
import logging
import sys
from dataclasses import dataclass, field
from pathlib import Path

from parser.ast import OrgDocument
from services.OrgScanner import OrgScanner, Worker
from services.store import Store
from services.journal import JournalService


DEFAULT_VAULT = Path("/home/nrdc/org/roam/vault")
DEFAULT_DB = Path("/home/nrdc/org/roam/.orgparser/index.db")
DEFAULT_LOG = Path("orgparser.log")


# ============================================================================
# Resultado de uma execução, usado para montar o resumo e a entrada de diário
# ============================================================================

@dataclass
class RunReport:
    processed: list[Path] = field(default_factory=list)
    failed: list[tuple[Path, str]] = field(default_factory=list)

    @property
    def total(self) -> int:
        return len(self.processed) + len(self.failed)

    def as_journal_body(self) -> list[str]:
        lines = [
            f"Processados: {len(self.processed)}/{self.total} arquivos.",
        ]

        if self.failed:
            lines.append("")
            lines.append("Falhas:")
            for path, message in self.failed:
                lines.append(f"- =={path.name}==: {message}")

        return lines


# ============================================================================
# Pipeline
# ============================================================================

def process_vault(
    vault: Path,
    store: Store,
    logger: logging.Logger,
    limit: int | None = None,
) -> RunReport:
    """
    Varre `vault`, processa (`Worker.process`) e persiste (`Store`) cada
    arquivo `.org` encontrado. Cada arquivo é isolado: uma falha não
    interrompe o restante da varredura.
    """
    files = OrgScanner.scan(vault)
    logger.info("Encontrados %d arquivos em %s", len(files), vault)

    if limit is not None:
        files = files[:limit]

    report = RunReport()

    for i, file in enumerate(files, start=1):
        logger.info("[%d/%d] Processando %s", i, len(files), file)

        try:
            document: OrgDocument = Worker.process(file)
            store.store_document(document)
        except Exception as e:
            logger.error("Falha ao processar %s: %s", file, e)
            report.failed.append((file, str(e)))
            continue

        report.processed.append(file)

    return report


def write_summary_entry(
    vault: Path,
    report: RunReport,
) -> None:
    """
    Registra uma entrada de diário resumindo a execução, seguindo as
    convenções do `services.journal.JournalService` (ZID, tag `:journal:`,
    arquivo do dia).
    """
    journal = JournalService(vault_path=vault)

    journal.append_entry(
        title="Reprocessamento do vault (orgparser)",
        body=report.as_journal_body(),
        tags=["orgparser", "sync"],
        keyword="DONE" if not report.failed else "TODO",
    )


# ============================================================================
# CLI
# ============================================================================

def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)

    parser.add_argument(
        "--vault", type=Path, default=DEFAULT_VAULT,
        help=f"Caminho do vault org-roam (default: {DEFAULT_VAULT})",
    )
    parser.add_argument(
        "--db", type=Path, default=DEFAULT_DB,
        help=f"Caminho do banco SQLite (default: {DEFAULT_DB})",
    )
    parser.add_argument(
        "--limit", type=int, default=None,
        help="Processa apenas os N primeiros arquivos encontrados (default: todos)",
    )
    parser.add_argument(
        "--no-journal", action="store_true",
        help="Não registra a entrada de diário ao final da execução",
    )
    parser.add_argument(
        "--log", type=Path, default=DEFAULT_LOG,
        help=f"Caminho do arquivo de log (default: {DEFAULT_LOG})",
    )

    return parser


def build_logger(log_path: Path) -> logging.Logger:
    logger = logging.getLogger("orgparser")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.FileHandler(log_path, mode="w", encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    return logger


def main() -> int:
    args = build_arg_parser().parse_args()
    logger = build_logger(args.log)

    if not args.vault.is_dir():
        logger.error("Vault não encontrado: %s", args.vault)
        return 1

    with Store(args.db) as store:
        report = process_vault(args.vault, store, logger, limit=args.limit)

    logger.info(
        "Concluído: %d/%d arquivos processados, %d falhas.",
        len(report.processed), report.total, len(report.failed),
    )

    if not args.no_journal:
        write_summary_entry(args.vault, report)
        logger.info("Entrada de diário registrada.")

    return 1 if report.failed else 0


if __name__ == "__main__":
    sys.exit(main())
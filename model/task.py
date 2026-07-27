"""model/task.py

Modelo de domínio para tarefas extraídas de documentos Org.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(slots=True)
class Task:
    """Representação de uma tarefa Org."""

    id: str | None

    path: Path

    title: str

    keyword: str | None

    priority: str | None

    tags: list[str] = field(default_factory=list)

    properties: dict[str, str] = field(default_factory=dict)

    body: str = ""

    line_begin: int = 0
    line_end: int = 0

    parent_id: str | None = None

    children: list["Task"] = field(default_factory=list)

    @property
    def is_task(self) -> bool:
        return self.keyword is not None

    def __repr__(self):
        return (
            f"Task("
            f"id={self.id!r}, "
            f"title={self.title!r}, "
            f"keyword={self.keyword!r})"
        )
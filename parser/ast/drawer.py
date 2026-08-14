"""parser/ast/drawer.py
Drawers em org-mode.
"""
from __future__ import annotations

__author__  = "n-rosenthal"
__version__ = "0.1"
__date__    = "2026-08-14"

from dataclasses import dataclass, field


@dataclass(slots=True)
class OrgDrawer:
    """Representa um drawer arbitrário do Org-mode."""
    name: str

    # Drawers estruturados (ex.: PROPERTIES)
    metadata: dict[str, str] = field(default_factory=dict)

    # Conteúdo textual (LOGBOOK, RESULTS, CUSTOM...)
    content: list[str] = field(default_factory=list)

    @property
    def is_structured(self) -> bool:
        return bool(self.metadata)

    @property
    def is_empty(self) -> bool:
        return not self.metadata and not self.content

    def __repr__(self) -> str:
        return (
            f"OrgDrawer("
            f"name={self.name!r}, "
            f"metadata={len(self.metadata)}, "
            f"content={len(self.content)})"
        )

    def serialize(self) -> list[str]:
        lines = [f":{self.name}:"]
        if self.metadata:
            for key, value in self.metadata.items():
                lines.append(f":{key}: {value}")
        else:
            lines.extend(self.content)
        lines.append(":END:")
        return lines

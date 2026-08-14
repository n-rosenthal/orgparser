"""parser/ast/_interfaces.py
Interfaces para objetos =contâiner= e =pesquisáveis=.
Essas interfaces são implementadas por /drawers/ e /headlines/ org.
"""
from __future__ import annotations

__author__  = "n-rosenthal"
__version__ = "0.1"
__date__    = "2026-08-14"

from typing import Generator, Protocol

from .drawer import OrgDrawer


class _HasDrawers(Protocol):
    drawers: list[OrgDrawer]


class DrawerContainerMixin:
    """Compartilhado por qualquer nó que tenha uma lista `drawers`."""
    __slots__ = ()  # obrigatório: evita reintroduzir __dict__ em classes com slots=True

    def drawer(self: _HasDrawers, name: str) -> OrgDrawer | None:
        name = name.upper()
        for drawer in self.drawers:
            if drawer.name.upper() == name:
                return drawer
        return None

    def has_drawer(self: _HasDrawers, name: str) -> bool:
        return self.drawer(name) is not None

    def ensure_drawer(self: _HasDrawers, name: str) -> OrgDrawer:
        drawer = self.drawer(name)
        if drawer is None:
            drawer = OrgDrawer(name=name.upper())
            self.drawers.append(drawer)
        return drawer

    def remove_drawer(self: _HasDrawers, name: str) -> None:
        name = name.upper()
        self.drawers[:] = [d for d in self.drawers if d.name.upper() != name]


class SearchableMixin:
    """Compartilhado por qualquer nó que tenha `walk()`."""
    __slots__ = ()

    def walk(self) -> Generator["OrgHeadline", None, None]:
        raise NotImplementedError

    def find_id(self, id_: str) -> "OrgHeadline | None":
        return next((n for n in self.walk() if n.id == id_), None)

    def find_title(self, title: str) -> "OrgHeadline | None":
        return next((n for n in self.walk() if n.title == title), None)

    def find_tag(self, tag: str) -> list["OrgHeadline"]:
        return [n for n in self.walk() if tag in n.tags]

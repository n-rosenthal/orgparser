"""parser/ast
Árvore de Sintaxe Abstrata (AST) para documentos Org.
"""
from .drawer    import OrgDrawer
from .headline  import OrgHeadline
from .document  import OrgDocument

OrgElement = OrgDocument | OrgHeadline | OrgDrawer
"""`OrgElement`: um `OrgDocument`, um `OrgHeadline`, ou um `OrgDrawer`."""

__all__ = ["OrgDrawer", "OrgHeadline", "OrgDocument", "OrgElement"]

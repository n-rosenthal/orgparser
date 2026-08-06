"""parser/lexer/regex.py

Expressões regulares utilizadas pelo lexer de documentos Org.
"""

from __future__ import annotations

import re
from re import Pattern

# Document metadata
DOCUMENT_METADATA_RE: Pattern[str] = re.compile(
    r"""
    ^
    \#\+
    (?P<key>[A-Za-z][A-Za-z0-9_-]*)
    :
    \s*
    (?P<value>.*)
    $
    """,
    re.VERBOSE,
)

# Headlines
HEADLINE_RE: Pattern[str] = re.compile(
    r"""
    ^
    (?P<stars>\*+)
    \s+

    (?:(?P<keyword>[A-Z][A-Z0-9_-]+)\s+)?

    (?:\[\#(?P<priority>[A-Z])\]\s+)?

    (?P<title>.*?)

    (?:\s+:(?P<tags>[A-Za-z0-9_@#%:]+):)?

    $
    """,
    re.VERBOSE,
)

# Planning line (validação da linha inteira — já existe)
PLANNING_RE: Pattern[str] = re.compile(
    r"""
    ^
    (?:
        (?:SCHEDULED|DEADLINE|CLOSED):
        \s*
        <[^>]+>
        \s*
    )+
    $
    """,
    re.VERBOSE,
)

# Planning entry (extração de cada par key/value dentro da linha)
PLANNING_ENTRY_RE: Pattern[str] = re.compile(
    r"""
    (?P<key>SCHEDULED|DEADLINE|CLOSED)
    :
    \s*
    (?P<value><[^>]+>)
    """,
    re.VERBOSE,
)

# Drawers
DRAWER_BEGIN_RE: Pattern[str] = re.compile(
    r"""
    ^
    :
    (?P<name>[A-Za-z][A-Za-z0-9_-]*)
    :
    $
    """,
    re.VERBOSE,
)

DRAWER_END_RE: Pattern[str] = re.compile(
    r"^:END:$"
)

# Drawer properties

PROPERTY_RE: Pattern[str] = re.compile(
    r"""
    ^
    :
    (?P<key>[A-Za-z][A-Za-z0-9_-]*)
    :
    \s*
    (?P<value>.*)
    $
    """,
    re.VERBOSE,
)

# Planning line

PLANNING_RE: Pattern[str] = re.compile(
    r"""
    ^
    (?:
        (?:SCHEDULED|DEADLINE|CLOSED):
        \s*
        <[^>]+>
        \s*
    )+
    $
    """,
    re.VERBOSE,
)

# Blocks

BEGIN_BLOCK_RE: Pattern[str] = re.compile(
    r"""
    ^
    \#\+BEGIN_
    (?P<name>[A-Za-z0-9_+-]+)
    (?P<arguments>.*)
    $
    """,
    re.VERBOSE,
)

END_BLOCK_RE: Pattern[str] = re.compile(
    r"""
    ^
    \#\+END_
    (?P<name>[A-Za-z0-9_+-]+)
    $
    """,
    re.VERBOSE,
)
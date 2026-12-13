# SPDX-License-Identifier: MIT
"""Bundled brand logos: the icon for a tool code, and the product an MCP server or plugin is named after."""
import functools
import json
import re
from pathlib import Path

ICONS = Path(__file__).resolve().parent / "web" / "icons"
BRANDED_KINDS = {"mcp_server", "plugin", "extension"}
# Common packaging words around a product name: mcp-server-github, server-github, github-mcp, gopls-lsp.
AFFIXES = (("mcp-server-", ""), ("server-", ""), ("", "-mcp-server"), ("", "-mcp"), ("", "-lsp"), ("", "-plugin"))
ROOT_FILL = re.compile(r'<svg[^>]*\sfill="#([0-9A-Fa-f]{6})"')


@functools.cache
def table():
    """(alias -> code, alias -> code for brands whose name may start a longer item name)."""
    data = json.loads((Path(__file__).parent / "brands.json").read_text(encoding="utf-8"))
    exact = {a: code for code, b in data.items() for a in b["aliases"]}
    prefix = {a: code for code, b in data.items() if b["prefix"] for a in b["aliases"]}
    return exact, prefix


def _forms(name):
    """The name, lower-case with dashes and without an npm scope, then with one packaging affix removed."""
    base = re.sub(r"[\s_.]+", "-", name.strip().lower()).split("/")[-1]
    forms = [base]
    for pre, suf in AFFIXES:
        if base.startswith(pre) and base.endswith(suf) and len(base) > len(pre) + len(suf):
            forms.append(base[len(pre):len(base) - len(suf)])
    return forms


@functools.cache
def match(name):
    """Brand code for an item name, or None. Exact aliases only; a few brands also claim names they start
    (claude-md-management -> claude). No fuzzy matching, so a near miss keeps its topic icon."""
    exact, prefix = table()
    forms = _forms(name or "")
    hits = [exact[f] for f in forms if f in exact] or [prefix[f.split("-")[0]] for f in forms
                                                      if f.split("-")[0] in prefix]
    return hits[0] if hits else None


@functools.cache
def icon(folder, code):
    """(url, dark_tile) for icons/<folder>/<code>.svg, or (None, False). A very light one-colour glyph sits on a
    dark tile; multi-colour icons carry their own colours and stay on the light tile."""
    if not code or not (ICONS / folder / f"{code}.svg").is_file():
        return None, False
    m = ROOT_FILL.search((ICONS / folder / f"{code}.svg").read_text(encoding="utf-8"))
    r, g, b = (int(m.group(1)[i:i + 2], 16) / 255 for i in (0, 2, 4)) if m else (0, 0, 0)
    return f"icons/{folder}/{code}.svg", 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.6


def for_item(item):
    """(url, dark_tile) of the product logo for an item of a branded kind, else (None, False)."""
    if item.get("kind") not in BRANDED_KINDS:
        return None, False
    return icon("brands", match(item.get("name")))

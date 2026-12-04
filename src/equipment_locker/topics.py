# SPDX-License-Identifier: MIT
"""Pick a topic icon for an item from keywords in its name and description (topics.json)."""
import functools
import json
import re
import zlib
from pathlib import Path

NAME_WEIGHT = 3
WORD = re.compile(r"[a-z0-9]+")


@functools.cache
def table():
    """(icons as [(icon, keywords)] in table order, fallback pool)."""
    data = json.loads((Path(__file__).parent / "topics.json").read_text(encoding="utf-8"))
    return [(icon, tuple(words)) for icon, words in data["icons"].items()], tuple(data["pool"])


def _text(value):
    return " " + " ".join(WORD.findall((value or "").lower())) + " "


def _score(keywords, name, desc):
    total = 0
    for kw in keywords:
        phrase = _text(kw)
        total += NAME_WEIGHT * (phrase in name) + (phrase in desc)
    return total


@functools.cache
def pick(name, description=None):
    """Best-matching icon; ties go to table order; no match -> a stable pool icon chosen by the name."""
    icons, pool = table()
    words, desc = _text(name.replace("_", " ")), _text(description)
    best, top = None, 0
    for icon, keywords in icons:
        score = _score(keywords, words, desc)
        if score > top:
            best, top = icon, score
    return best or pool[zlib.crc32((name or "").encode()) % len(pool)]

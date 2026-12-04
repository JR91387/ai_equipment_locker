# SPDX-License-Identifier: MIT
"""The source URL an item declares about itself: http(s) only, no credentials, nothing else kept."""
import functools
import json
import os
import re
from urllib.parse import urlsplit

URL_MAX = 300
READ_MAX = 2 * 1024 * 1024
SCP = re.compile(r"^git@([A-Za-z0-9.-]+):(.+)$")
SHORTHAND = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
FIELDS = ("repository", "homepage", "source", "url", "repo")


def clean(url):
    """Normalised https/http URL without query, fragment or `.git`; None if unsafe or not a web URL."""
    if not isinstance(url, str):
        return None
    url = url.strip()
    if not url or len(url) > URL_MAX:
        return None
    url = url.removeprefix("git+")
    scp = SCP.match(url)
    if scp:
        url = f"https://{scp.group(1)}/{scp.group(2)}"
    try:
        parts = urlsplit(url)
        host = parts.hostname
    except ValueError:
        return None
    if parts.scheme not in ("http", "https") or not host or "@" in parts.netloc:
        return None
    path = parts.path.rstrip("/").removesuffix(".git")
    out = f"{parts.scheme}://{parts.netloc}{path}"
    return out if len(out) <= URL_MAX else None


def _candidate(key, value):
    if key == "repository" and isinstance(value, dict):
        value = value.get("url")
    if key == "repo":
        ok = isinstance(value, str) and SHORTHAND.match(value)
        return f"https://github.com/{value}" if ok else None
    return value if isinstance(value, str) else None


def from_fields(d):
    """First declared repository/homepage/source/url/repo value that cleans to a URL."""
    for key in FIELDS:
        url = clean(_candidate(key, d.get(key)))
        if url:
            return url
    return None


def _read_json(path):
    try:
        if os.path.islink(path) or not os.path.isfile(path):
            return None
        with open(path, "rb") as f:
            data = json.loads(f.read(READ_MAX))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


@functools.lru_cache(maxsize=64)
def _cached_json(path, mtime_ns):
    return _read_json(path)


def _json(path):
    try:
        return _cached_json(str(path), os.stat(path).st_mtime_ns)
    except OSError:
        return None


def _plugins_root(plugin_dir):
    """(plugins folder, marketplace name) when plugin_dir sits in marketplaces/<mkt>/ or cache/<mkt>/."""
    path = os.path.abspath(str(plugin_dir))
    while True:
        parent, base = os.path.split(path)
        if base == "plugins" and os.path.isdir(os.path.join(path, "marketplaces")):
            break
        if parent == path:
            return None
        path = parent
    rel = os.path.relpath(os.path.abspath(str(plugin_dir)), path).split(os.sep)
    if len(rel) >= 3 and rel[0] in ("marketplaces", "cache"):
        return path, rel[1]
    return None


def _with_path(url, src):
    sub = src.get("path")
    if url and url.startswith("https://github.com/") and isinstance(sub, str) and sub.strip("/"):
        ref = src.get("ref") if isinstance(src.get("ref"), str) else "HEAD"
        return clean(f"{url}/tree/{ref or 'HEAD'}/{sub.strip('/').removeprefix('./')}")
    return url


def _entry_url(entry, root, mkt):
    for key in ("repository", "homepage"):
        url = clean(_candidate(key, entry.get(key)))
        if url:
            return url
    src = entry.get("source")
    if isinstance(src, dict):
        if src.get("url"):
            return _with_path(clean(src["url"]), src)
        if src.get("source") == "github" and isinstance(src.get("repo"), str):
            return clean(_candidate("repo", src["repo"]))
        return None
    if isinstance(src, str) and src.startswith("./"):
        return _relative(src, root, mkt)
    return None


def _relative(src, root, mkt):
    known = (_json(os.path.join(root, "known_marketplaces.json")) or {}).get(mkt)
    meta = known.get("source") if isinstance(known, dict) else None
    if not (isinstance(meta, dict) and meta.get("source") == "github"):
        return None
    base = clean(_candidate("repo", meta.get("repo")))
    sub = src[2:].strip("/")
    return clean(f"{base}/tree/HEAD/{sub}") if base and sub else base


def from_marketplace(plugin_dir, name):
    """Source URL a Claude Code marketplace lists for plugin `name`, or None."""
    where = _plugins_root(plugin_dir)
    if not where:
        return None
    root, mkt = where
    data = _json(os.path.join(root, "marketplaces", mkt, ".claude-plugin", "marketplace.json"))
    plugins = data.get("plugins") if data else None
    for entry in plugins if isinstance(plugins, list) else ():
        if isinstance(entry, dict) and entry.get("name") == name:
            return _entry_url(entry, root, mkt)
    return None

# SPDX-License-Identifier: MIT
"""Source URLs: cleaned, http(s) only, never from MCP configs, stored on items without history noise."""
import json
import tempfile
import unittest
from pathlib import Path

import helpers  # noqa: F401

from equipment_locker import db, itemread, places, scan, sources
from equipment_locker.items import collect
from equipment_locker.probe import Budget

DOC = places.load()


def make(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text if isinstance(text, str) else json.dumps(text))


class TestClean(unittest.TestCase):
    def test_normalises(self):
        self.assertEqual(sources.clean("git+https://github.com/o/r.git"), "https://github.com/o/r")
        self.assertEqual(sources.clean("git@github.com:o/r.git"), "https://github.com/o/r")
        self.assertEqual(sources.clean("https://x.dev/a/b/?q=1#frag"), "https://x.dev/a/b")
        self.assertEqual(sources.clean("http://x.dev"), "http://x.dev")

    def test_rejects(self):
        for bad in ("https://user:pw@x.dev/a", "https://tok@x.dev/a", "ftp://x.dev/a", "https:///a",
                    "file:///srv/data", "https://x.dev/" + "a" * 300, "", None, 5):
            self.assertIsNone(sources.clean(bad), bad)


class TestFields(unittest.TestCase):
    def test_from_fields(self):
        self.assertEqual(sources.from_fields({"homepage": "https://h.dev/x"}), "https://h.dev/x")
        self.assertEqual(sources.from_fields({"repository": {"url": "git+https://g.dev/o/r.git"}, "homepage": "https://h.dev"}),
                         "https://g.dev/o/r")
        self.assertEqual(sources.from_fields({"repo": "o/r"}), "https://github.com/o/r")
        self.assertIsNone(sources.from_fields({"repo": "not a repo", "source": {"url": "https://x.dev"}}))
        self.assertEqual(sources.from_fields({"repository": "ftp://x", "url": "https://u.dev"}), "https://u.dev")

    def test_readers(self):
        tmp = Path(tempfile.mkdtemp())
        make(tmp / "a.md", "---\nname: A\nhomepage: https://a.dev/x?y=1\n---\n")
        self.assertEqual(itemread.frontmatter(tmp / "a.md"),
                         {"name": "A", "source_url": "https://a.dev/x"})
        make(tmp / "plugin.json", {"name": "p", "repository": {"type": "git", "url": "git+https://g.dev/o/p.git"}})
        self.assertEqual(itemread.manifest(tmp / "plugin.json")["source_url"], "https://g.dev/o/p")


class TestMarketplace(unittest.TestCase):
    def setUp(self):
        self.plugins = Path(tempfile.mkdtemp()) / "home" / "alice" / ".claude" / "plugins"
        mk = self.plugins / "marketplaces" / "mk"
        make(self.plugins / "known_marketplaces.json",
             {"mk": {"source": {"source": "github", "repo": "o/r"}}, "loc": {"source": {"source": "directory", "path": "/srv/data"}}})
        make(mk / ".claude-plugin" / "marketplace.json", {"plugins": [
            {"name": "p1", "source": {"source": "git-subdir", "url": "https://github.com/x/mono.git", "path": "pkg/p1", "ref": "main"}},
            {"name": "p2", "source": "./plugins/p2"},
            {"name": "p3", "homepage": "https://p3.dev/?a=1", "source": "./plugins/p3"},
            {"name": "p4", "source": {"source": "github", "repo": "q/p4"}}]})
        for n in ("p1", "p2", "p3", "p4"):
            make(mk / "plugins" / n / ".claude-plugin" / "plugin.json", {"name": n})

    def test_urls(self):
        mk = self.plugins / "marketplaces" / "mk" / "plugins"
        found = {n: sources.from_marketplace(mk / n, n) for n in ("p1", "p2", "p3", "p4")}
        self.assertEqual(found["p1"], "https://github.com/x/mono/tree/main/pkg/p1")
        self.assertEqual(found["p2"], "https://github.com/o/r/tree/HEAD/plugins/p2")
        self.assertEqual(found["p3"], "https://p3.dev")
        self.assertEqual(found["p4"], "https://github.com/q/p4")

    def test_collect_from_cache_layout(self):
        make(self.plugins / "cache" / "mk" / "p2" / "1.0" / "plugin.json", {"name": "p2"})
        found = {i[1]: i[4] for i in collect(self.plugins / "cache", "plugins", "dir", Budget(1000))}
        self.assertEqual(found, {"p2": "https://github.com/o/r/tree/HEAD/plugins/p2"})

    def test_cache_dir_and_unknown(self):
        cache = self.plugins / "cache" / "mk" / "p2" / "1.0"
        make(cache / "plugin.json", "{}")
        self.assertEqual(sources.from_marketplace(cache, "p2"), "https://github.com/o/r/tree/HEAD/plugins/p2")
        self.assertIsNone(sources.from_marketplace(cache, "nope"))
        self.assertIsNone(sources.from_marketplace(self.plugins.parent, "p2"))

    def test_directory_marketplace_gives_none(self):
        make(self.plugins / "marketplaces" / "loc" / ".claude-plugin" / "marketplace.json",
             {"plugins": [{"name": "z", "source": "./z"}]})
        self.assertIsNone(sources.from_marketplace(self.plugins / "marketplaces" / "loc" / "z", "z"))


class TestStored(unittest.TestCase):
    def test_mcp_urls_never_kept(self):
        tmp = Path(tempfile.mkdtemp())
        make(tmp / ".mcp.json", {"mcpServers": {"docs": {"url": "https://mcp.dev/sse", "homepage": "https://h.dev"}}})
        found = collect(tmp / ".mcp.json", "settings", "file", Budget(100))
        self.assertEqual([i[1] for i in found], ["docs"])
        self.assertTrue(all(i[4] is None for i in found))

    def test_migration_and_round_trip(self):
        conn = db.open_db(":memory:")
        self.addCleanup(conn.close)
        self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], db.migrations()[-1][0])
        self.assertIn("source_url", [r["name"] for r in conn.execute("PRAGMA table_info(item)")])
        home = Path(tempfile.mkdtemp()) / "home" / "alice"
        skill = home / ".claude" / "skills" / "one" / "SKILL.md"
        make(skill, "---\nname: one\nhomepage: https://one.dev/\n---\n")
        opts = {"platform": "linux", "machine": "t", "env": {}, "current_home": home, "users": "me",
                "projects": False, "sweep": False, "limits": {"depth": 4, "max_entries": 50000, "size_max_files": 100}}
        scan.run(conn, DOC, opts)
        q = "SELECT source_url FROM item WHERE name = 'one'"
        self.assertEqual(conn.execute(q).fetchone()[0], "https://one.dev")
        before = conn.execute("SELECT COUNT(*) FROM item_change").fetchone()[0]
        make(skill, "---\nname: one\nhomepage: https://two.dev/\n---\n")
        conn.execute("UPDATE location SET mtime = 0")  # make the next scan see the folder as changed
        scan.run(conn, DOC, opts)
        self.assertEqual(conn.execute(q).fetchone()[0], "https://two.dev")
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM item_change").fetchone()[0], before)
        conn.execute("UPDATE item SET source_url = NULL")  # a catalogue from before 008
        conn.execute("INSERT INTO recollect (location_id) SELECT id FROM location")
        scan.run(conn, DOC, opts)
        self.assertEqual(conn.execute(q).fetchone()[0], "https://two.dev")
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM recollect").fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()

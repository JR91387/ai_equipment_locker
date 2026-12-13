# SPDX-License-Identifier: MIT
"""Product logos for items: exact names, packaging affixes and opted-in prefixes only, never a near miss."""
import unittest

import helpers  # noqa: F401  (puts src/ on the path)

from equipment_locker import brands


class TestBrands(unittest.TestCase):
    def test_exact_and_alias(self):
        self.assertEqual(brands.match("github"), "github")
        self.assertEqual(brands.match("GitHub"), "github")
        self.assertEqual(brands.match("gdocs"), "google-docs")
        self.assertEqual(brands.match("postgres"), "postgresql")

    def test_packaging_affixes_and_scope(self):
        self.assertEqual(brands.match("@modelcontextprotocol/server-github"), "github")
        self.assertEqual(brands.match("mcp-server-notion"), "notion")
        self.assertEqual(brands.match("linear-mcp"), "linear")
        self.assertEqual(brands.match("gopls-lsp"), "go")
        self.assertEqual(brands.match("typescript_lsp"), "typescript")

    def test_prefix_only_where_allowed(self):
        self.assertEqual(brands.match("claude-md-management"), "claude")
        self.assertEqual(brands.match("react-three-fiber"), "react")
        self.assertIsNone(brands.match("linear-algebra"))  # linear does not claim names it starts

    def test_no_match(self):
        for name in ("pal", "brag", "githubby", "code-review", "", None):
            self.assertIsNone(brands.match(name), name)

    def test_for_item_only_branded_kinds(self):
        self.assertEqual(brands.for_item({"kind": "plugin", "name": "github"})[0], "icons/brands/github.svg")
        self.assertEqual(brands.for_item({"kind": "skill", "name": "github"}), (None, False))

    def test_multicolour_stays_light(self):
        self.assertFalse(brands.icon("tools", "codex")[1])
        self.assertTrue(brands.icon("tools", "huggingface")[1])


if __name__ == "__main__":
    unittest.main()

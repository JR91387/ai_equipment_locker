# SPDX-License-Identifier: MIT
import unittest
from pathlib import Path

from equipment_locker import topics

ICONS = Path(topics.__file__).parent / "web" / "icons" / "topics"


class TopicsTest(unittest.TestCase):
    def test_keyword_in_name(self):
        self.assertEqual(topics.pick("sql-explainer"), "database")
        self.assertEqual(topics.pick("github-pr"), "brand-github")

    def test_name_outweighs_description(self):
        self.assertEqual(topics.pick("github-pr", "Explain a SQL query"), "brand-github")

    def test_description_used_when_name_says_nothing(self):
        self.assertEqual(topics.pick("helper", "Run sqlite queries"), "database")

    def test_whole_words_only(self):
        self.assertNotEqual(topics.pick("prism"), "brand-github")

    def test_fallback_is_stable_pool_icon(self):
        _, pool = topics.table()
        first = topics.pick("zzqx-unmatched")
        self.assertIn(first, pool)
        topics.pick.cache_clear()
        self.assertEqual(topics.pick("zzqx-unmatched"), first)

    def test_every_icon_is_bundled(self):
        icons, pool = topics.table()
        for name in [i for i, _ in icons] + list(pool):
            self.assertTrue((ICONS / f"{name}.svg").is_file(), name)


if __name__ == "__main__":
    unittest.main()

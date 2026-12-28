"""The reference: 12 categories, 100 entries, the same fields and the same code in three languages."""
import ast
import re
import unittest

from scripts.assessments import from_disk
from scripts.pages import entries_of, entry_errors, published, reference_errors
from scripts.validate_curriculum import MANIFEST, parse_json


class ReferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        manifest = parse_json(from_disk(MANIFEST))
        cls.categories, cls.lessons = published(manifest, "reference-category"), published(manifest, "lesson")

    def test_every_category(self):
        self.assertEqual(len(self.categories), 12)
        self.assertEqual(sum(category["targetEntries"] for category in self.categories), 100)
        self.assertEqual(reference_errors(self.categories, self.lessons, from_disk), [])

    def test_every_python_example_can_be_read(self):
        for category in self.categories:
            for heading, body in entries_of(from_disk(category["localizedPaths"]["en"])):
                for block in re.findall(r"^```python\n(.*?)\n```$", body, re.S | re.M):
                    with self.subTest(heading=heading):
                        ast.parse(block)

    def test_a_broken_entry_is_found(self):
        heading, body = entries_of(from_disk(self.categories[0]["localizedPaths"]["en"]))[0]
        self.assertEqual(entry_errors(body, "en"), [], heading)
        self.assertEqual(entry_errors(body.replace("**Caution:** ", ""), "en"), ["missing or repeated field"])
        self.assertEqual(entry_errors(body.replace("https://", "http://"), "en"),
                         ["it needs a lesson in the same language and an official page"])

    def test_a_changed_page_is_found(self):
        path = self.categories[0]["localizedPaths"]["es"]
        for old, new, expected in (("\n## ", "\n### ", "wrong number of entries"),
                                   ("\n```\n", "\n# more\n```\n", "differ from the English page"),
                                   ("README.es.md) · [Doc", "README.md) · [Doc", "in the same language"),
                                   ("\n---\n", "\n~~~bash\nls\n~~~\n---\n", "three backticks")):
            with self.subTest(expected=expected):
                def read(name):
                    text = from_disk(name)
                    return text.replace(old, new, 1) if name == path else text
                self.assertIn(old, from_disk(path))
                self.assertIn(expected, "\n".join(reference_errors(self.categories, self.lessons, read)))
        # Without the lessons, every link is unknown.
        self.assertIn("unknown lesson", "\n".join(reference_errors(self.categories, [], from_disk)))


if __name__ == "__main__":
    unittest.main()

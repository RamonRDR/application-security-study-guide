"""The reference: 12 categories, 100 entries, the same fields and the same code in three languages."""
import ast
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABELS = {
    "en": ("Form", "Example", "Caution", "Learn", "Documentation"),
    "pt-BR": ("Forma", "Exemplo", "Cuidado", "Aprenda", "Documentação"),
    "es": ("Forma", "Ejemplo", "Cuidado", "Aprende", "Documentación"),
}
CODE = re.compile(r"^```[a-z]+\n.*?\n```$", re.S | re.M)
LINKS = re.compile(r"\]\(\.\./\.\./modules/([a-z0-9/-]+)/README(?:\.[A-Za-z-]+)?\.md\) · \[[^]]+\]\((https://[^)\s]+)\)$", re.M)


def reference_categories():
    manifest = json.loads((ROOT / "curriculum/manifest.json").read_text(encoding="utf-8"))
    entries = [entry for module in manifest["modules"] for entry in module["entries"]]
    lessons = {entry["id"].replace(".", "/", 1) for entry in entries
               if entry["type"] == "lesson" and entry["status"] == "published"}
    return [entry for entry in entries if entry["type"] == "reference-category" and entry["status"] == "published"], lessons


def entries_of(text):
    """Split a page into its entries: the heading and the rest, until the line of the navigation."""
    parts = re.split(r"^## ", text.rsplit("\n---\n", 1)[0], flags=re.M)[1:]
    return [tuple(part.split("\n", 1)) for part in parts]


def entry_errors(body, language):
    """The five fields, once each and in this order."""
    form, example, caution, learn, documentation = LABELS[language]
    marks = [f"\n**{form}**\n", f"\n**{example}**\n", f"\n**{caution}:** ", f"\n**{learn}:** [", f" · [{documentation}]("]
    places = [body.find(mark) for mark in marks]
    if any(body.count(mark) != 1 for mark in marks) or places != sorted(places) or not body[:places[0]].strip():
        return ["missing or repeated field"]
    errors = [] if len(CODE.findall(body)) == 2 else ["it needs two blocks of code"]
    return errors + ([] if len(LINKS.findall(body)) == 1 else ["it needs a lesson and an official page"])


class ReferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.categories, cls.lessons = reference_categories()

    def pages(self, category):
        return {language: entries_of((ROOT / path).read_text(encoding="utf-8"))
                for language, path in category["localizedPaths"].items()}

    def test_every_entry_has_its_fields(self):
        seen = set()
        for category in self.categories:
            pages = self.pages(category)
            for language, entries in pages.items():
                self.assertEqual(len(entries), category["targetEntries"], (category["id"], language))
                for heading, body in entries:
                    self.assertEqual(entry_errors(body, language), [], (category["id"], language, heading))
            for heading, _body in pages["en"]:
                self.assertNotIn(heading, seen)
                seen.add(heading)
        self.assertEqual(len(seen), 100)

    def test_the_three_languages_agree(self):
        for category in self.categories:
            same = {language: [(heading, CODE.findall(body), LINKS.findall(body)) for heading, body in entries]
                    for language, entries in self.pages(category).items()}
            self.assertEqual(same["en"], same["pt-BR"], category["id"])
            self.assertEqual(same["en"], same["es"], category["id"])

    def test_every_lesson_is_published(self):
        for category in self.categories:
            for heading, body in self.pages(category)["en"]:
                self.assertIn(LINKS.findall(body)[0][0], self.lessons, heading)

    def test_every_python_example_can_be_read(self):
        for category in self.categories:
            for heading, body in self.pages(category)["en"]:
                for block in re.findall(r"^```python\n(.*?)\n```$", body, re.S | re.M):
                    with self.subTest(heading=heading):
                        ast.parse(block)

    def test_a_broken_entry_is_found(self):
        heading, body = self.pages(self.categories[0])["en"][0]
        self.assertEqual(entry_errors(body, "en"), [], heading)
        self.assertEqual(entry_errors(body.replace("**Caution:** ", ""), "en"), ["missing or repeated field"])
        self.assertEqual(entry_errors(body.replace("https://", "http://"), "en"), ["it needs a lesson and an official page"])


if __name__ == "__main__":
    unittest.main()

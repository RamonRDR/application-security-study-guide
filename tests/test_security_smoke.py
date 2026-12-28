import json
import re
import tempfile
import unittest
from pathlib import Path

from scripts.security_smoke import ROOT, SOURCE, flaws, is_open, stages
from stockgate.attacks import ATTACKS

PLANTED = re.compile(r"PLANTED FLAW: ([a-z-]+)")
OWASP = {"A%02d:2025" % number for number in range(1, 11)}


class StageTests(unittest.TestCase):
    def test_the_repository_has_stages(self):
        self.assertEqual(stages()[0].name, "0.1")

    def test_version_order_and_other_folders(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ("0.10", "0.9", "1.0", "requirements", "0.1-draft"):
                (root / name).mkdir()
            (root / "0.2").write_text("a file is not a stage", encoding="utf-8")
            self.assertEqual([path.name for path in stages(root)], ["0.9", "0.10", "1.0"])

    def test_each_stage_reports_its_own_version(self):
        for stage in stages():
            with self.subTest(stage=stage.name):
                self.assertIn('__version__ = "%s.' % stage.name, (stage / "app/__init__.py").read_text(encoding="utf-8"))

    def test_no_stage_is_an_error(self):
        with tempfile.TemporaryDirectory() as folder, self.assertRaises(ValueError):
            stages(Path(folder))


class FlawTests(unittest.TestCase):
    def test_every_flaw_has_one_attack(self):
        names = [flaw["id"] for flaw in flaws()]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(sorted(names), sorted(ATTACKS))

    def test_every_flaw_names_its_module_and_category(self):
        manifest = json.loads((ROOT / "curriculum/manifest.json").read_text(encoding="utf-8"))
        modules = {module["id"] for module in manifest["modules"]}
        for flaw in flaws():
            with self.subTest(flaw=flaw["id"]):
                self.assertEqual(set(flaw), {"id", "module", "fixedIn", "owasp"})
                self.assertIn(flaw["module"], modules)
                self.assertIn(flaw["owasp"], OWASP)

    def test_a_flaw_is_open_until_its_stage(self):
        flaw = {"fixedIn": "0.10"}
        self.assertEqual([is_open(flaw, Path(name)) for name in ("0.9", "0.10", "1.0")], [True, False, False])

    def test_the_code_marks_exactly_the_open_flaws(self):
        for stage in stages():
            marked = []
            for path in sorted((stage / "app").rglob("*")):
                if path.suffix in (".py", ".html"):
                    marked += PLANTED.findall(path.read_text(encoding="utf-8"))
            with self.subTest(stage=stage.name):
                self.assertEqual(sorted(marked), sorted(flaw["id"] for flaw in flaws() if is_open(flaw, stage)))

    def test_attacks_name_no_other_machine(self):
        """Every address in the file is this machine or a name reserved for examples."""
        text = (SOURCE / "attacks.py").read_text(encoding="utf-8")
        for host in re.findall(r"https?://([A-Za-z0-9.-]+)", text):
            with self.subTest(host=host):
                self.assertTrue(host == "127.0.0.1" or host.endswith(".example"))


if __name__ == "__main__":
    unittest.main()

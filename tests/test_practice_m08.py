"""The programs and the invented logs of module M08."""
import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

from scripts.validate import ROOT

FOLDER = ROOT / "practice/m08"
INCIDENT = FOLDER / "responding-to-an-incident"
DAYS = [INCIDENT / "events/2026-06-10.jsonl", INCIDENT / "events/2026-06-11.jsonl"]


def load(path):
    spec = importlib.util.spec_from_file_location("practice_m08_" + path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(module, *arguments):
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        code = module.main([str(argument) for argument in arguments])
    return code, output.getvalue()


class AffectedTests(unittest.TestCase):
    def setUp(self):
        self.program = load(FOLDER / "a-list-of-components/affected.py")
        self.sbom = Path(self.enterContext(tempfile.TemporaryDirectory())) / "sbom.json"

    def ask(self, package, fixed, version="1.11.2", **changes):
        content = {"bomFormat": "CycloneDX", "components": [{"name": "typing-extensions", "version": version}], **changes}
        self.sbom.write_text(json.dumps(content), encoding="utf-8")
        return run(self.program, package, fixed, self.sbom)

    def test_versions_are_numbers(self):
        for version, fixed, code in (("1.11.2", "1.11.10", 1), ("4.16.0", "4.9", 0), ("0.16.0", "0.16.0", 0),
                                     ("1.0", "1.0.0", 0), ("1", "1.0.1", 1)):
            with self.subTest(version=version, fixed=fixed):
                self.assertEqual(self.ask("Typing_Extensions", fixed, version)[0], code)

    def test_a_package_outside_the_list_is_said(self):
        code, text = self.ask("sqlite", "3.50")
        self.assertEqual(code, 0)
        self.assertIn("sqlite is not in the list", text)

    def test_no_answer_is_not_a_good_answer(self):
        for answer in (self.ask("typing-extensions", "2.0rc1"), self.ask("typing-extensions", "2", version="1.0b1"),
                       self.ask("typing-extensions", "2", bomFormat="other"), self.ask("typing-extensions", "2", components=[]),
                       run(self.program, "a", "1", self.sbom.with_name("missing.json")), run(self.program, "a")):
            self.assertEqual(answer[0], 2)


class IncidentTests(unittest.TestCase):
    def test_the_alerts_of_the_published_stage(self):
        alerts = load(ROOT / "stockgate/1.0/app/alerts.py")
        self.assertEqual(run(alerts, DAYS[0]), (0, "0 alert(s)\n"))
        code, text = run(alerts, DAYS[1])
        self.assertEqual(code, 1)
        self.assertEqual([line.split()[1] for line in text.splitlines()[:-1]], ["203.0.113.50", "bruno", "elena", "bruno"])

    def test_following_the_address_and_the_person(self):
        follow = load(INCIDENT / "follow.py")
        _code, text = run(follow, "from", "203.0.113.50", *reversed(DAYS))
        lines = text.splitlines()
        self.assertEqual((lines[-1], lines[0][:19]), ("21 event(s)", "2026-06-11T02:11:04"))
        self.assertEqual([line.rpartition("order=")[2] for line in lines if "order=" in line], ["31", "32", "33", "35", "36", "38"])
        _code, text = run(follow, "who", "elena", *DAYS)
        self.assertEqual(text.count("192.0.2.77"), 6)
        self.assertEqual(run(follow, "who")[0], 2)

    def test_the_addresses_are_only_for_documentation(self):
        for day in DAYS:
            for line in day.read_text(encoding="utf-8").splitlines():
                self.assertRegex(json.loads(line)["from"], r"\A(192\.0\.2|198\.51\.100|203\.0\.113)\.\d+\Z")


if __name__ == "__main__":
    unittest.main()

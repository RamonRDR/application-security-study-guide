"""The checker of the practice, without starting a portal. scripts/security_smoke.py starts them."""
import io
import tempfile
import unittest
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from practice import check
from scripts.security_smoke import SOURCE, apply_fix, flaws, read_fixes

STAFF = "staff-page-open-to-suppliers"


class CheckerTests(unittest.TestCase):
    def setUp(self):
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.log = self.folder / "log.txt"
        self.log.write_text('INFO: 127.0.0.1:5 - "GET /orders HTTP/1.1" 200 OK\n', encoding="utf-8")

        @contextmanager
        def running(folder):
            yield SimpleNamespace(log=self.log)

        self.enterContext(mock.patch.object(check, "running", running))

    def attack(self, result, flaw=STAFF):
        with mock.patch.dict(check.ATTACKS, {flaw: mock.Mock(side_effect=[result])}):
            return check.attack(self.folder, flaw)

    def test_the_result_of_an_attack(self):
        self.assertEqual(self.attack(False), [])
        self.assertEqual(self.attack(True), [STAFF + ": the attack still works"])
        self.assertEqual(self.attack(AssertionError("first\nana cannot log in\n")),
                         [STAFF + ": the attack could not be tried: ana cannot log in"])
        self.assertEqual(self.attack(TypeError()), [STAFF + ": the attack could not be tried: TypeError"])

    def test_an_internal_error_is_not_a_refusal(self):
        self.log.write_text('INFO: 127.0.0.1:5 - "GET /staff/people?a=1 HTTP/1.1" 500 Internal Server Error\n',
                            encoding="utf-8")
        self.assertEqual(self.attack(False), [STAFF + ": the attack caused an internal error: GET /staff/people"])
        self.assertEqual(self.attack(False, "error-with-details"), [])

    def test_the_result_of_the_normal_use(self):
        uses = {"works": lambda portal: True, "stopped": lambda portal: None, "refused": mock.Mock(
            side_effect=AssertionError("ana cannot log in")), "also works": lambda portal: True}
        with mock.patch.object(check, "USES", uses):
            self.assertEqual(check.normal_use(self.folder), [
                "normal use: this no longer works: stopped", "normal use: refused: ana cannot log in"])

    def test_a_module_means_all_of_its_flaws(self):
        names = [flaw["id"] for flaw in flaws() if flaw["module"] == "M02"]
        self.assertEqual(check.choose(["M02"]), names)
        self.assertEqual(check.choose([names[1], "M02"]), [names[1], names[0], names[2]])
        for wrong in ("M00", "m02", "unknown"):
            with self.subTest(name=wrong), self.assertRaises(ValueError):
                check.choose([wrong])

    def test_exit_code_and_report(self):
        (self.folder / "app").mkdir()
        (self.folder / "app/main.py").touch()
        for found in ([], ["the reason"]):
            output = io.StringIO()
            with mock.patch.object(check, "check", return_value=found), redirect_stdout(output):
                self.assertEqual(check.main([STAFF, "--folder", str(self.folder)]), bool(found))
            self.assertEqual(output.getvalue().splitlines(), ["problem: the reason"][:len(found)] + [
                "1 flaw(s) attacked, %d normal use(s): %d problem(s)." % (len(check.USES), len(found))])

    def test_wrong_arguments(self):
        for arguments in ([STAFF, "--folder", str(self.folder)], [], ["unknown", "--folder", str(SOURCE / "0.1")]):
            with self.subTest(arguments=arguments), redirect_stderr(io.StringIO()), \
                    self.assertRaises(SystemExit) as end:
                check.main(arguments)
            self.assertEqual(end.exception.code, 2)


class FixTests(unittest.TestCase):
    def test_each_flaw_with_examples_has_a_right_and_a_wrong_one(self):
        results = {}
        for fix in read_fixes():
            results.setdefault(fix["flaw"], set()).add(bool(fix["problems"]))
        for flaw, found in results.items():
            with self.subTest(flaw=flaw):
                self.assertIn(flaw, check.ATTACKS)
                self.assertEqual(found, {True, False})

    def test_the_examples_fit_the_stages(self):
        for fix in read_fixes():
            with self.subTest(fix=fix["name"]), tempfile.TemporaryDirectory() as folder:
                apply_fix(fix, Path(folder) / "copy")

    def test_an_example_that_no_longer_fits_is_an_error(self):
        fix = dict(read_fixes()[0], changes=[{"file": "app/main.py", "old": "no such text", "new": ""}])
        with tempfile.TemporaryDirectory() as folder, self.assertRaisesRegex(ValueError, "must appear once"):
            apply_fix(fix, Path(folder) / "copy")


if __name__ == "__main__":
    unittest.main()

"""The programs of module M06. The certificates need openssl, and without it only that part is skipped."""
import contextlib
import importlib.util
import io
import ssl
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.validate import ROOT

FOLDER = ROOT / "practice/m06"


def load(path):
    spec = importlib.util.spec_from_file_location("practice_m06_" + Path(path).stem, FOLDER / path)
    module = importlib.util.module_from_spec(spec)
    # try_clients.py imports the file beside it, as it does when the learner runs it.
    sys.path.insert(0, str((FOLDER / path).parent))
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.pop(0)
    return module


class ThreeToolsTests(unittest.TestCase):
    def test_only_the_key_stops_a_changed_message(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            load("choosing-the-right-tool/three_tools.py").main()
        self.assertEqual([line.split()[-1] for line in output.getvalue().splitlines()[2:]],
                         ["refused", "accepted", "accepted", "refused"])


class FindMomentTests(unittest.TestCase):
    def test_a_code_of_the_clock_is_found_and_a_random_one_is_not(self):
        find = load("numbers-nobody-can-guess/find_moment.py")
        now = 1_800_000_000
        self.assertEqual(find.find_moment(find.code_from_clock(now - 3599), now, find.HOUR), now - 3599)
        self.assertIsNone(find.find_moment(find.code_from_clock(now - 3600), now, find.HOUR))
        self.assertIsNone(find.find_moment(find.secrets.token_urlsafe(15), now, find.HOUR))


class ClientTests(unittest.TestCase):
    def setUp(self):
        self.program = load("checking-the-other-side/try_clients.py")

    def test_what_each_client_checks(self):
        checks = {}
        for client in self.program.CLIENTS:
            if client.__name__ in ("default", "no_checks"):
                context = client(None)
                checks[client.__name__] = (context.verify_mode, context.check_hostname)
        self.assertEqual(checks, {"default": (ssl.CERT_REQUIRED, True), "no_checks": (ssl.CERT_NONE, False)})

    def test_only_the_last_client_reaches_only_the_partner(self):
        if self.program.find_openssl() is None:
            self.skipTest("openssl is not installed")
        with tempfile.TemporaryDirectory() as folder:
            rows = list(self.program.try_all(Path(folder)))
        self.assertEqual(len(rows), 12)
        reached = {}
        for server, client, result in rows:
            if result == "has the key":
                reached.setdefault(client, []).append(server)
            else:
                self.assertTrue(result.startswith("refused: "), result)
        self.assertEqual(reached, {"no_checks": ["partner", "impostor", "neighbor"],
                                   "no_name": ["partner", "neighbor"], "one_more_authority": ["partner"]})


class HistoryTests(unittest.TestCase):
    def git(self, folder, *arguments):
        return subprocess.run(["git", *arguments], cwd=folder, capture_output=True, text=True, encoding="utf-8",
                              timeout=30, check=True).stdout

    def test_the_commits_are_the_ones_of_the_lesson(self):
        program = load("a-secret-in-the-history/make_history.py")
        # Git writes read-only files, and Windows may refuse to delete them.
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as parent:
            folder = Path(parent) / "history"
            program.make(folder)
            log = self.git(folder, "log", "--oneline")
            now = self.git(folder, "grep", "-n", "practice-only")
            past = self.git(folder, "log", "--all", "--oneline", "-S", "practice-only")
        lesson = (ROOT / "modules/m06/a-secret-in-the-history/README.md").read_text(encoding="utf-8")
        for text in (log, now, past):
            self.assertIn("```text\n" + text + "```", lesson)
        self.assertNotIn("Try the new server", log)


if __name__ == "__main__":
    unittest.main()

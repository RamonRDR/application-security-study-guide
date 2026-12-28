"""The programs of module M03: the reader of tokens with its missing checks, and its solution."""
import re
import subprocess
import sys
import unittest

from scripts.validate import ROOT

FOLDER = ROOT / "practice/m03/mistakes-with-jwt"


def results(module):
    """Run the program as the learner does, and return the result of each token."""
    done = subprocess.run([sys.executable, "-B", "try_tokens.py", module], cwd=FOLDER, capture_output=True,
                          text=True, encoding="utf-8", timeout=30, check=True)
    return dict(re.split(r"\s{2,}", line, maxsplit=1) for line in done.stdout.splitlines())


class TokenTests(unittest.TestCase):
    def test_the_first_reader_lacks_checks(self):
        found = results("validator")
        self.assertEqual(len(found), 8)
        self.assertEqual([name for name, result in found.items() if result.startswith("refused")],
                         ["claims changed after signing"])
        self.assertEqual(found["algorithm none, no signature"], "accepted as carla")
        self.assertEqual(found["not a token"], "internal error: ValueError")

    def test_the_solution_accepts_only_the_good_token(self):
        found = results("fixed")
        self.assertEqual(found.pop("good"), "accepted as ana")
        self.assertEqual(len(found), 7)
        for name, result in found.items():
            with self.subTest(token=name):
                self.assertTrue(result.startswith("refused: "), result)

    def test_the_answer_shows_the_solution(self):
        code = (FOLDER / "fixed.py").read_text(encoding="utf-8")
        shown = code[code.index("def read_token"):]
        for suffix in ("", ".pt-BR", ".es"):
            with self.subTest(language=suffix):
                answers = (ROOT / f"modules/m03/answers/README{suffix}.md").read_text(encoding="utf-8")
                self.assertIn(shown, answers)


if __name__ == "__main__":
    unittest.main()

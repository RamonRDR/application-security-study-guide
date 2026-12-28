"""The programs of module M05: the label, the page with a policy and the rules of CORS, with their solutions."""
import json
import subprocess
import sys
import unittest

from scripts.validate import ROOT

FOLDER = ROOT / "practice/m05"


def run(folder, *arguments):
    """Run a program as the learner does, and return its lines."""
    done = subprocess.run([sys.executable, "-B", *arguments], cwd=FOLDER / folder, capture_output=True,
                          text=True, encoding="utf-8", timeout=30, check=True)
    return done.stdout.splitlines()


def answers(module):
    """Return the policy and the page of two requests."""
    return json.loads(run("content-security-policy", "-c",
                          "import json, %s as page; print(json.dumps([page.answer(), page.answer()]))" % module)[0])


class LabelTests(unittest.TestCase):
    def test_the_first_label_obeys_the_supplier(self):
        lines = run("scripts-in-a-comment", "try_label.py")
        self.assertEqual(len(lines), 9)
        self.assertEqual([line for line in lines if line.endswith(" ok")], [lines[1]])

    def test_the_solution_shows_every_text(self):
        lines = run("scripts-in-a-comment", "try_label.py", "fixed")
        self.assertEqual(len(lines), 9)
        self.assertTrue(all(line.endswith(" ok") for line in lines), lines)


class PolicyTests(unittest.TestCase):
    def test_the_first_policy_allows_every_script(self):
        self.assertIn("'unsafe-inline'", answers("page")[0][0])

    def test_the_solution_has_a_new_nonce_only_in_its_own_script(self):
        nonces = set()
        for policy, page in answers("fixed"):
            nonce = policy.split("'nonce-")[1].split("'")[0]
            nonces.add(nonce)
            self.assertNotIn("unsafe-inline", policy)
            self.assertEqual(page.count(nonce), 1)
            self.assertIn('<script nonce="%s">document.getElementById("own")' % nonce, page)
        self.assertEqual(len(nonces), 2)


class OriginTests(unittest.TestCase):
    def column(self, letter, *arguments):
        """Return the origins that may read with one rule."""
        lines = run("cors-without-holes", "try_origins.py", *arguments)
        self.assertEqual(len(lines), 7)
        place = lines[0].rindex(letter)
        return [line.split()[0] for line in lines[1:] if line[place] == "R"]

    def test_every_first_rule_accepts_someone_else(self):
        for letter in "ABCD":
            with self.subTest(rule=letter):
                found = self.column(letter)
                self.assertEqual(found[0], "https://app.nortefrio.example")
                self.assertGreater(len(found), 1)

    def test_the_solution_accepts_only_the_partner(self):
        self.assertEqual(self.column("E"), [])
        self.assertEqual(self.column("E", "fixed"), ["https://app.nortefrio.example"])


class AnswerTests(unittest.TestCase):
    def test_the_answers_show_the_solutions(self):
        for name, start, end in (("scripts-in-a-comment", "def web_address", None),
                                 ("content-security-policy", "def answer", "\n\n\nif __name__"),
                                 ("cors-without-holes", "ALLOWED =", None)):
            code = (FOLDER / name / "fixed.py").read_text(encoding="utf-8")
            shown = code[code.index(start):code.index(end) if end else None].strip()
            for suffix in ("", ".pt-BR", ".es"):
                with self.subTest(practice=name, language=suffix):
                    page = (ROOT / ("modules/m05/answers/README%s.md" % suffix)).read_text(encoding="utf-8")
                    self.assertIn(shown, page)


if __name__ == "__main__":
    unittest.main()

"""The small programs of module M02."""
import contextlib
import importlib.util
import io
import itertools
import json
import pickle
import sqlite3
import unittest
from pathlib import Path

FOLDER = Path(__file__).resolve().parents[1] / "practice/m02"


def load(path):
    spec = importlib.util.spec_from_file_location("practice_m02_" + Path(path).stem, FOLDER / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def output_of(function):
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        function()
    return output.getvalue()


class ThreeTextsTests(unittest.TestCase):
    def setUp(self):
        self.texts = load("data-that-becomes-code/three_texts.py")

    def test_python(self):
        self.assertEqual(self.texts.shipping_joined("1 + 1"), 6)
        self.assertEqual(self.texts.shipping_apart("2"), 10)
        with self.assertRaises(ValueError):
            self.texts.shipping_apart("1 + 1")

    def test_sql(self):
        with contextlib.closing(sqlite3.connect(":memory:")) as db:
            db.execute("CREATE TABLE orders (company TEXT, item TEXT)")
            db.execute("INSERT INTO orders VALUES (?, ?)", ("O'Brien Papers", "Envelopes"))
            with self.assertRaises(sqlite3.OperationalError):
                self.texts.find_joined(db, "O'Brien Papers")
            self.assertEqual(self.texts.find_apart(db, "O'Brien Papers"), [("Envelopes",)])

    def test_lines(self):
        note = "Ready\nstatus=approved"
        self.assertEqual(self.texts.read_joined(self.texts.write_joined(note))["status"], "approved")
        self.assertEqual(json.loads(self.texts.write_apart(note)), {"status": "open", "note": note})

    def test_the_program(self):
        self.assertEqual(output_of(self.texts.main).count("joined:"), 3)


class FindLabelTests(unittest.TestCase):
    def setUp(self):
        self.find = load("running-system-commands/find_label.py")

    def test_normal_use(self):
        for name, way in self.find.WAYS.items():
            with self.subTest(way=name):
                self.assertEqual(way("tape").stdout.splitlines(), ["Serra Azul: Packing tape"])

    def test_only_the_shell_runs_a_second_command(self):
        text = "tape && echo this also ran"
        self.assertIn("this also ran", self.find.with_shell(text).stdout)
        self.assertEqual(self.find.with_list(text).stdout, "")

    def test_only_the_separator_stops_an_option(self):
        self.assertIn("Vale Verde", self.find.with_list("--every-company").stdout)
        answer = self.find.with_separator("--every-company")
        self.assertEqual((answer.returncode, answer.stdout), (0, ""))


class GreetingTests(unittest.TestCase):
    def test_a_value_is_never_read_again(self):
        greeting = load("templates-from-users/greeting.py")
        values = {"company": "{{ phone }}", "phone": "555-0101"}
        self.assertEqual(greeting.fill_in_turns("{{ company }}", values), "555-0101")
        self.assertEqual(greeting.fill_once("{{ company }}", values), "{{ phone }}")
        self.assertEqual(greeting.fill_once("{{ 1 + 1 }} {{ role }}", values), "{{ 1 + 1 }} {{ role }}")


class SavedSearchTests(unittest.TestCase):
    def setUp(self):
        self.saved = load("unsafe-deserialization/saved_search.py")

    def test_pickle_runs_before_the_check(self):
        def read():
            with self.assertRaises(ValueError):
                self.saved.read_with_pickle(pickle.dumps(self.saved.Surprise()))
        self.assertIn("this ran", output_of(read))

    def test_json_has_only_data_and_one_form(self):
        good = {"search": "tape", "sort": "price"}
        self.assertEqual(self.saved.read_with_json(json.dumps(good).encode()), good)
        for wrong in ([], {}, dict(good, role="staff"), dict(good, search=1), dict(good, search="a" * 101),
                      dict(good, sort="price DESC"), dict(good, sort=[])):
            with self.subTest(wrong=wrong), self.assertRaises(ValueError):
                self.saved.read_with_json(json.dumps(wrong).encode())
        for wrong in (b"", b" " * 1001, pickle.dumps(good)):
            with self.subTest(wrong=wrong[:10]), self.assertRaises(ValueError):
                self.saved.read_with_json(wrong)

    def test_the_program(self):
        text = output_of(self.saved.main)
        self.assertEqual((text.count("accepted:"), text.count("refused:")), (2, 3))


class MeasureTests(unittest.TestCase):
    def setUp(self):
        self.measure = load("slow-regular-expressions/measure.py")

    def test_the_two_expressions_accept_the_same_texts(self):
        for size in range(7):
            for letters in itertools.product("1 -x", repeat=size):
                text = "".join(letters)
                self.assertEqual(bool(self.measure.SLOW.fullmatch(text)), bool(self.measure.FAST.fullmatch(text)), text)

    def test_it_stops_at_the_first_slow_input(self):
        times = {4: 0.1, 6: 0.3}
        found = self.measure.measure(None, (4, 6, 8), 0.2, lambda _expression, text: times[len(text) - 1])
        self.assertEqual(found, [(4, 0.1), (6, 0.3)])


if __name__ == "__main__":
    unittest.main()

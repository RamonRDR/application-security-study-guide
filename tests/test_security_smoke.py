import unittest

from sample.app import Users, greeting


class DefenseTests(unittest.TestCase):
    def setUp(self):
        self.users = Users()
        self.addCleanup(self.users.close)
        self.users.add("ana", "correct horse")

    def test_unknown_and_empty_names_are_refused(self):
        for name in ("", "bia", "ana' --", "ANA"):
            with self.subTest(name=name):
                self.assertFalse(self.users.login(name, "correct horse"))

    def test_the_password_is_not_stored(self):
        for row in self.users.connection.execute("SELECT salt, hash FROM users"):
            self.assertNotIn(b"correct horse", b"".join(row))

    def test_quotes_are_escaped(self):
        self.assertNotIn('"', greeting('" onload="x'))


if __name__ == "__main__":
    unittest.main()

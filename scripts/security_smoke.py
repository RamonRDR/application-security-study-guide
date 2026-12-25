"""Attack the sample program with harmless inputs and check that its defenses hold.

Standard library only; the database lives in memory and every name is fictional.
"""
from sample.app import Users, greeting


def expect(label, actual, expected):
    if actual != expected:
        raise AssertionError("%s: expected %r, got %r" % (label, expected, actual))
    print("ok  " + label)


def run():
    users = Users()
    try:
        users.add("ana", "correct horse")
        users.add("bia", "correct horse")
        expect("the right password is accepted", users.login("ana", "correct horse"), True)
        expect("a wrong password is refused", users.login("ana", "wrong"), False)
        expect("SQL in the name does not open the login", users.login("' OR '1'='1", "correct horse"), False)
        stored = users.connection.execute("SELECT hash FROM users").fetchall()
        expect("equal passwords have different hashes", len(set(stored)), 2)
        expect("HTML in the name is shown as text", greeting("<b>ana</b>"), "<p>Hello, &lt;b&gt;ana&lt;/b&gt;</p>")
    finally:
        users.close()


if __name__ == "__main__":
    run()
    print("Security smoke: 5 checks passed.")

"""Three interpreters that receive a text written by two people: the code and the visitor."""
import json
import sqlite3


def shipping_joined(weight):
    """Python reads the text. eval runs any expression, so this function is wrong on purpose."""
    return eval(f"{weight} * 5")


def shipping_apart(weight):
    return int(weight) * 5


def find_joined(db, company):
    """SQLite reads the text."""
    return db.execute(f"SELECT item FROM orders WHERE company = '{company}'").fetchall()


def find_apart(db, company):
    return db.execute("SELECT item FROM orders WHERE company = ?", (company,)).fetchall()


def write_joined(note):
    """Another program reads the text, one field in each line."""
    return f"status=open\nnote={note}\n"


def read_joined(text):
    return dict(line.split("=", 1) for line in text.splitlines())


def write_apart(note):
    return json.dumps({"status": "open", "note": note})


def attempt(function, *values):
    try:
        return function(*values)
    except (ValueError, sqlite3.Error) as error:
        return f"{type(error).__name__}: {error}"


def main():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE orders (company TEXT, item TEXT)")
    db.execute("INSERT INTO orders VALUES ('O''Brien Papers', 'Envelopes')")
    print("1. Python: weight 1 + 1")
    print("   joined:", attempt(shipping_joined, "1 + 1"))
    print("   apart: ", attempt(shipping_apart, "1 + 1"))
    print("2. SQL: company O'Brien Papers")
    print("   joined:", attempt(find_joined, db, "O'Brien Papers"))
    print("   apart: ", attempt(find_apart, db, "O'Brien Papers"))
    print("3. Lines: a note with a line break")
    note = "Ready\nstatus=approved"
    print("   joined:", read_joined(write_joined(note)))
    print("   apart: ", json.loads(write_apart(note)))
    db.close()


if __name__ == "__main__":
    main()

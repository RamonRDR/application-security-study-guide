# Upgrading Stored Passwords

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Move stored passwords to a slow hash without asking everyone for a new one

## Prerequisites

[Hash, Signature or Encryption](../choosing-the-right-tool/README.md). Do **not** delete the folder `data` in this lesson. If you do not have one, start the portal once and stop it.

## Concepts

Someone copied the database. The passwords are SHA-256, so nobody reads them directly. The attacker calculates the SHA-256 of each common password and looks for it in the table. The limit of guesses does not help, because all this happens far from the portal.

SHA-256 has two problems here. It is fast, and speed serves the attacker. And equal passwords have equal hashes, so one calculation tests everyone at once. The answers are:

- **A slow hash.** scrypt spends time and memory on purpose. We use 16 MB of memory and 5 rounds, one of the settings of the [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html). OWASP prefers Argon2id, which needs a package. scrypt comes with Python.
- **A salt.** Random bytes, different for each person, enter the calculation. They are stored with the hash and are not a secret. Each guess now tests one person.

How do we move the old passwords, if nobody knows them? Waiting for each login leaves the person who never comes back unprotected. So we do it in two steps. Today, we calculate the scrypt of the old SHA-256, for everyone. At the next login of each person, the portal knows the password for a moment, and stores the direct form.

## Examples

First, measure on your machine:

```bash
python -m timeit -s "import hashlib" "hashlib.sha256(b'guess').digest()"
python -m timeit -s "import hashlib" "hashlib.scrypt(b'guess', salt=b'0123456789abcdef', n=2**14, r=8, p=5)"
```

The proof, in `tests/test_security.py`. The second test builds the data of yesterday:

```python
import hashlib
from contextlib import closing
from app.database import connect, prepare


def stored(portal, name):
    with closing(connect(portal.state.folder)) as db:
        return db.execute("SELECT password FROM people WHERE name = ?", (name,)).fetchone()[0]


def test_a_stored_password_is_slow_to_try(portal):
    assert stored(portal, "ana").startswith("scrypt$")


def test_an_old_password_is_protected_before_the_login(portal, visitor):
    old = hashlib.sha256(b"ana-practice").hexdigest()
    with closing(connect(portal.state.folder)) as db, db:
        db.execute("UPDATE people SET password = ?", (old,))
        db.execute("PRAGMA user_version = 3")
    prepare(portal.state.folder)
    assert stored(portal, "ana").startswith("scrypt-of-sha256$") and old not in stored(portal, "ana")
    assert visitor.post("/login", data={"name": "ana", "password": "ana-practice"}).status_code == 200
    assert stored(portal, "ana").startswith("scrypt$")
```

Add this to the end of `app/passwords.py`, with the three imports at the top:

```python
import hashlib
import hmac
import secrets

# 2**COST rounds of 8 blocks, 5 times: 16 MB of memory and some tenths of a second for each try.
COST, BLOCKS, TIMES = 14, 8, 5


def scrypt(text: str, salt: str, cost: int, blocks: int, times: int) -> str:
    return hashlib.scrypt(text.encode(), salt=bytes.fromhex(salt), n=2**cost, r=blocks, p=times,
                          maxmem=256 * blocks * 2**cost, dklen=32).hex()


def hash_password(password: str, kind: str = "scrypt") -> str:
    """The numbers stay with the hash, so that they can grow later without losing the old ones."""
    salt = secrets.token_hex(16)
    return f"{kind}${COST}${BLOCKS}${TIMES}${salt}${scrypt(password, salt, COST, BLOCKS, TIMES)}"


def wrap_old_hash(old: str) -> str:
    """Protect a SHA-256 of an earlier stage today, without knowing the password."""
    return hash_password(old, "scrypt-of-sha256")


def check_password(password: str, stored: str | None) -> bool:
    """Without a stored password the work is the same, so the time does not tell which names exist."""
    kind, cost, blocks, times, salt, expected = (stored or NOBODY).split("$")
    text = hashlib.sha256(password.encode()).hexdigest() if kind == "scrypt-of-sha256" else password
    same = hmac.compare_digest(scrypt(text, salt, int(cost), int(blocks), int(times)), expected)
    return same and stored is not None


def is_old(stored: str) -> bool:
    return not stored.startswith(f"scrypt${COST}${BLOCKS}${TIMES}$")


# Nobody has this password.
NOBODY = hash_password(secrets.token_hex(16))
```

In `app/database.py`, delete the old `hash_password` and the import of `hashlib`. If there is a line `FORMAT = 3`, delete it too. Add the function `upgrade` and replace `prepare`:

```python
from app.passwords import hash_password, wrap_old_hash

# The number of the tables and of what they keep. SQLite stores it in the file as user_version.
FORMAT = 4


def upgrade(connection: sqlite3.Connection) -> None:
    """Bring the data of an earlier stage to this one in one transaction: all of it, or nothing."""
    with connection:
        # Nobody else writes from here on, so two portals that start together do not do it twice.
        connection.execute("BEGIN IMMEDIATE")
        version = connection.execute("PRAGMA user_version").fetchone()[0]
        # Nobody wrote the number in some folders, and SQLite answers 0. Their tables say if they are of format 3.
        if version == 0 and "last_step" in [column["name"] for column in connection.execute("PRAGMA table_info(people)")]:
            version = 3
        if version == 3:
            for person in connection.execute("SELECT id, password FROM people").fetchall():
                connection.execute("UPDATE people SET password = ? WHERE id = ?",
                                   (wrap_old_hash(person["password"]), person["id"]))
            version = 4
        if version != FORMAT:
            raise RuntimeError("This folder has the data of another stage. Delete it and start again")
        connection.execute(f"PRAGMA user_version = {FORMAT}")


def prepare(folder: Path) -> None:
    """Create the tables and the fictional data the first time, and upgrade them when they are old."""
    exists = (folder / "stockgate.db").exists()
    connection = connect(folder)
    try:
        if exists:
            upgrade(connection)
            return
        connection.executescript(TABLES + f"PRAGMA user_version = {FORMAT};")
        people = [(*person[:-1], hash_password(person[-1])) for person in PEOPLE]
        connection.executemany("INSERT INTO people (id, name, company, role, phone, greeting, password)"
                               " VALUES (?, ?, ?, ?, ?, ?, ?)", people)
        connection.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", ORDERS)
        connection.commit()
    finally:
        connection.close()
```

In `app/access.py`, `hash_password` now comes from `app.passwords`. Change the imports and replace `login`:

```python
from app.database import Database
from app.passwords import check_password, hash_password, is_old, problem_with


@router.post("/login")
def login(request: Request, db: Database, name: Annotated[str, Form(max_length=100)],
          password: Annotated[str, Form(max_length=1000)], code: Annotated[str, Form(max_length=10)] = "") -> Response:
    count_try(db, request, name)
    person = db.execute("SELECT * FROM people WHERE name = ?", (name,)).fetchone()
    right = check_password(password, person["password"] if person else None)
    # One answer for every mistake, so that nobody learns which part was right.
    if not right or person is None or (
            person["second_factor"] and not use_code(db, person["id"], person["second_factor"], code)):
        raise HTTPException(401, "Wrong name, password or code")
    forget_tries(db, request, name)
    if is_old(person["password"]):
        # Only now the portal knows the password, so this is the moment to store it in the new way.
        db.execute("UPDATE people SET password = ? WHERE id = ?", (hash_password(password), person["id"]))
    response = go_to("/orders")
    sessions.start(db, request, response, person["id"])
    return response
```

In `reset`, change the field to `password: Annotated[str, Form(max_length=1000)]` too. The tests log in many times, so they use less work with the same algorithm. In `tests/conftest.py`, import `passwords` with `from app import passwords`, and add these lines to the fixture `portal`, before `return create_app()`:

```python
    monkeypatch.setattr(passwords, "COST", 4)
    monkeypatch.setattr(passwords, "NOBODY", passwords.hash_password("nobody"))
```

Run the tests and ask the checker about `fast-password-hash`. Then look at your real old data, start the portal, log in as Ana and look again, in another terminal:

```bash
python -c "import sqlite3; [print(*row) for row in sqlite3.connect('data/stockgate.db').execute('SELECT name, substr(password, 1, 36) FROM people')]"
```

## Expected results

On our machine, a guess with SHA-256 took less than a millionth of a second, and one with scrypt took 159 milliseconds:

```text
1000000 loops, best of 5: 338 nsec per loop
2 loops, best of 5: 159 msec per loop
```

Before the fix, the first test fails because the password is a plain SHA-256. After it, all pass. This is the table before the change, after the start of the portal and after the login of Ana, shortened by the command:

```text
carla 33975dca8b9a4e367f858b6821363b447a81
ana ee2d98b65f8d2caa436b1ef151b4fa834c2e
bruno 5d418b3f04393612e07920f51ecc48baa52d

carla scrypt-of-sha256$14$8$5$5d413de2eefe
ana scrypt-of-sha256$14$8$5$76d3943f142d
bruno scrypt-of-sha256$14$8$5$ea69ae06b0eb

carla scrypt-of-sha256$14$8$5$5d413de2eefe
ana scrypt$14$8$5$010874447e56bf011f6d41
bruno scrypt-of-sha256$14$8$5$ea69ae06b0eb
```

Nobody lost the password, and Bruno, who did not come back, is protected too. We also sent wrong logins to the running portal. A name that exists took 167 ms and one that does not took 168 ms, the median of 5 each.

## Common errors

Adding only a salt to the SHA-256: it is still fast. The salt is stored beside the hash, so whoever copies the table has it, and the attack of the checker uses it too. Searching with `WHERE password = ?`: with a salt, each calculation gives another text, so read the row and compare. "ImportError" with the name `hash_password`: some file still imports it from `app.database`. Raising the cost without a measurement: each login uses it too, and many at once can occupy the server.

## Safety

In a real service, copy the database before a change like this one, and try it first on the copy. That copy still has the fast hashes. Keep it closed, and delete it when the new version is confirmed. Older backups have them too.

## Guided activity

1. An attacker has the table of 1000 people and a list of 10 million passwords. With your two measurements, and one processor, calculate the time to try the whole list against everyone, before and after. Then calculate the time to try only the 1000 most common ones against Ana. What does the last number say?
2. A colleague calls `connection.commit()` after each person inside `upgrade`, "to save memory". The machine stops in the middle. Predict what happens at the next start, and to whom.
3. Next year, the machines are faster. Write a test that raises `COST` to 5, logs in as Ana, and shows that only her password changed.

Compare with the [answer](../answers/README.md#upgrading-stored-passwords).

## Summary

Store passwords with a slow hash, a salt for each person and the numbers of the calculation. Wrap the old hashes today, in one transaction, and store the direct form at the next login. Slow hashes gain time. They do not save a password that everyone tries first.

## Navigation

[Guide](../../../README.md) · [Previous: Hash, Signature or Encryption](../choosing-the-right-tool/README.md) · [Next: Numbers Nobody Can Guess](../numbers-nobody-can-guess/README.md)

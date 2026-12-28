# Session Identifiers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Replace a predictable session with a random one and renew it at login

## Prerequisites

[Passwords People Can Use](../passwords-people-can-use/README.md).

## Concepts

After the login, the browser does not send the password again. It sends a cookie with the identifier of a session, and the portal believes that whoever has the identifier is the person. For some hours, this value is worth as much as the password.

In Stockgate the identifiers are 1, 2, 3, because SQLite numbers the rows. Ana receives 2 and does not need any tool to know that 1 exists. A good identifier has three properties:

- **Nobody can guess it.** `secrets.token_urlsafe(32)` takes 32 random bytes, 256 bits, from the operating system. There is nothing to count and nothing to calculate.
- **The database does not reveal it.** The portal stores only the SHA-256 of the identifier. Whoever reads a copy of the database cannot use the open sessions.
- **The login creates it.** Each login has a new value, chosen by the server, and the old session of that browser ends.

The third one stops session fixation. Some systems give an identifier to every visitor and keep it after the login. There, an attacker plants a known identifier in the browser of the victim, waits for the login and uses the same value. Stockgate never did this, and the new test keeps it so.

Why is a fast hash good here, and bad for passwords? A password comes from a small world of words that people like, and a fast hash lets an attacker try that world quickly. Nobody can try 256 random bits, at any speed. The passwords of the portal still use a fast hash, and M06 changes that.

## Examples

The proof, in `tests/test_security.py`. If you do not have the import of `TestClient` from the first lesson, add it at the top:

```python
from fastapi.testclient import TestClient


def with_cookie(portal, value):
    return TestClient(portal, base_url="http://127.0.0.1", client=("127.0.0.1", 50000),
                      cookies={"stockgate_session": value})


def test_a_session_cannot_be_guessed(portal, log_in):
    log_in("carla")
    assert with_cookie(portal, "1").get("/profile").status_code == 401
```

In `app/database.py`, the identifier of `sessions` is now a text:

```sql
CREATE TABLE sessions (id TEXT PRIMARY KEY, person INTEGER NOT NULL REFERENCES people);
```

Put everything about sessions in one place, `app/sessions.py`:

```python
"""Sessions: a random identifier for the browser, and only its hash in the database."""
import hashlib
import os
import secrets
import sqlite3

from fastapi import Request
from fastapi.responses import Response

from app import clock

COOKIE = "stockgate_session"


def hash_token(token: str) -> str:
    """A fast hash is enough here, because nobody can guess 256 random bits. Passwords are different."""
    return hashlib.sha256(token.encode()).hexdigest()


def start(db: sqlite3.Connection, request: Request, response: Response, person: int) -> None:
    """Every login has a new identifier, and the old one of this browser stops working."""
    end(db, request)
    token = secrets.token_urlsafe(32)
    db.execute("INSERT INTO sessions (id, person) VALUES (?, ?)", (hash_token(token), person))
    # PLANTED FLAW: cookie-readable-by-scripts
    response.set_cookie(COOKIE, token)


def find_person(db: sqlite3.Connection, request: Request) -> sqlite3.Row | None:
    """Return the person of the session of this browser."""
    person: sqlite3.Row | None = db.execute(
        "SELECT people.* FROM sessions JOIN people ON people.id = sessions.person WHERE sessions.id = ?",
        (hash_token(request.cookies.get(COOKIE, "")),)).fetchone()
    return person


def end(db: sqlite3.Connection, request: Request) -> None:
    """End the session of this browser on the server."""
    db.execute("DELETE FROM sessions WHERE id = ?", (hash_token(request.cookies.get(COOKIE, "")),))
```

The next lessons use the imports `os` and `clock`. In `app/access.py`, add `from app import sessions`, delete the line `COOKIE = "stockgate_session"`, write `sessions.COOKIE` in the place of `COOKIE` in `logout`, and replace `current_person`:

```python
def current_person(request: Request, db: Database) -> sqlite3.Row:
    person = sessions.find_person(db, request)
    if person is None:
        raise HTTPException(401, "Log in first")
    return person
```

In `login`, everything after `forget_tries` becomes:

```python
    response = go_to("/orders")
    sessions.start(db, request, response, person["id"])
    return response
```

Delete the folder `data`, run the tests and ask the checker about `predictable-session`.

## Expected results

Before the fix, a visitor who never logged in opens the profile of Carla with the cookie `1`:

```text
E       AssertionError: assert 200 == 401
```

After it, the checker finds no problem. This is one login in the running portal: first the cookie of the browser, and then the row of the database. The values change each time:

```text
set-cookie: stockgate_session=i73b-1GnLRA0ad8W7iDsA0YIdzGDvw_0a4EGWm13MRU; Path=/; SameSite=lax
('8fcd667ad71fb9e35b11c8083861252cc39a3e898e0f08f48af86c612e0850b1', 2)
```

The second value does not open anything. The browser would have to send a text whose hash is that one.

## Common errors

Starting the numbers at 70000: Ana still subtracts one. Using the hash of the name, or the time of the login: both can be calculated. Using the module `random`: it is made for games and simulations, and M06 shows why. `NameError` with the name `COOKIE`: one use of it is still in `access.py`.

## Safety

The identifier is a secret while the session lives. Do not put it in an address, in a log or in a screenshot of a report. The one above belongs to a practice session that no longer exists.

## Guided activity

1. For each identifier, say if an attacker can find the session of Carla, and how: `carla-20261228`; the SHA-256 of `carla`; a random number from 1 to 1000000; `secrets.token_urlsafe(32)`.
2. Write the test `test_a_new_login_ends_the_old_session`: Ana logs in twice in the same browser, receives another identifier, and the first one stops working. The cookie is in `ana.cookies["stockgate_session"]`.
3. Remove the line `end(db, request)` from `start` and run your test. Which part fails? Put the line back.

Compare with the [answer](../answers/README.md#session-identifiers).

## Summary

Whoever has the identifier is the person. So take it from `secrets`, store only its hash, and create a new one at each login. A fast hash is fine for a long random value, and never for a password.

## Navigation

[Guide](../../../README.md) · [Previous: Passwords People Can Use](../passwords-people-can-use/README.md) · [Next: Protecting the Session Cookie](../protecting-the-session-cookie/README.md)

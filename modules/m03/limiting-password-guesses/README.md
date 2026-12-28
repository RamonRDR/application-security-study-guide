# Limiting Password Guesses

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Slow down guesses without letting an attacker lock out the real owner

## Prerequisites

[Errors That Say Too Much](../../m02/errors-that-say-too-much/README.md) and your folder `my-stockgate`, with the fixes of M02.

## Concepts

The login of Stockgate accepts any number of wrong passwords. An attacker does not type them at random. A program sends the most common ones first, and then the ones that leaked from other sites. A limit does not make a password better, but it makes the list too slow to try.

The hard question is what to count:

| Count by | What it stops | What goes wrong |
|---|---|---|
| Name | Many guesses against one person | Anyone who sends five wrong passwords closes the door of Ana |
| Address | One machine against many people | A whole office may share one address |
| Name and address together | One machine against one person | Many addresses, or one password against many names, still pass |

Stockgate uses the third. It does not stop everything, and it does not give the attacker a button to lock out the owner from another address.

Two details decide if the limit works. Count the try before you check the password, so that requests sent at the same moment are counted too. And save the count even when the answer is an error: the portal saves a request only when it succeeds, and a refused login does not.

## Examples

First the proof, in `tests/test_security.py`:

```python
def test_the_sixth_guess_waits(visitor):
    guess = {"name": "ana", "password": "wrong"}
    assert [visitor.post("/login", data=guess).status_code for _ in range(6)] == [401] * 5 + [429]
```

The limit needs the time. Create `app/clock.py`, so that a test can change the time later:

```python
"""The time in seconds. Tests change it instead of waiting."""
import time


def now() -> int:
    return int(time.time())
```

Add this table to `TABLES`, in `app/database.py`:

```sql
CREATE TABLE tries (name TEXT NOT NULL, address TEXT NOT NULL, at INTEGER NOT NULL);
```

Create `app/limits.py`:

```python
"""Slow down whoever guesses. The count belongs to one name and one address together."""
import sqlite3

from fastapi import HTTPException, Request

from app import clock

TRIES = 5
WINDOW = 15 * 60


def count_try(db: sqlite3.Connection, request: Request, name: str) -> None:
    """Count this try before checking the password, and refuse it when there were too many."""
    address = request.client.host if request.client else ""
    db.execute("DELETE FROM tries WHERE at <= ?", (clock.now() - WINDOW,))
    db.execute("INSERT INTO tries (name, address, at) VALUES (?, ?, ?)", (name, address, clock.now()))
    total, first = db.execute("SELECT COUNT(*), MIN(at) FROM tries WHERE name = ? AND address = ?",
                              (name, address)).fetchone()
    if total > TRIES:
        db.rollback()
        wait = first + WINDOW - clock.now()
        raise HTTPException(429, "Too many tries. Wait and try again", {"Retry-After": str(wait)})
    # Saved now, because a refused login ends in an error and the request saves nothing else.
    db.commit()


def forget_tries(db: sqlite3.Connection, request: Request, name: str) -> None:
    address = request.client.host if request.client else ""
    db.execute("DELETE FROM tries WHERE name = ? AND address = ?", (name, address))
```

In `app/access.py`, import the two functions and change the beginning of `login`. The rest of the function stays:

```python
from app.limits import count_try, forget_tries


@router.post("/login")
def login(request: Request, db: Database, name: Annotated[str, Form(max_length=100)],
          password: Annotated[str, Form()]) -> Response:
    count_try(db, request, name)
    person = db.execute("SELECT * FROM people WHERE name = ? AND password = ?",
                        (name, hash_password(password))).fetchone()
    if person is None:
        raise HTTPException(401, "Wrong name or password")
    forget_tries(db, request, name)
```

One question of M00 is still open: who chose the address? When a connection comes from `127.0.0.1`, Uvicorn believes the header `X-Forwarded-For`, which a proxy uses to say who the visitor is. Here there is no proxy, so any visitor can write it and look like someone new at each try. Turn that off in the last line of `app/__main__.py`:

```python
uvicorn.run(create_app(), host="127.0.0.1", port=8000, proxy_headers=False)
```

Delete the folder `data`, because the tables changed, and check:

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py unlimited-password-guesses
```

## Expected results

Before the fix, the sixth guess is treated like the first:

```text
E       assert [401, 401, 401, 401, 401, 401] == [401, 401, 401, 401, 401, 429]
```

After it, the tests pass and the checker finds no problem. In the running portal, the sixth wrong password receives this answer, shortened. The header says how many seconds to wait:

```text
HTTP/1.1 429 Too Many Requests
retry-after: 900

{"detail":"Too many tries. Wait and try again"}
```

We also sent seven guesses to the running portal, each with a different local address in `X-Forwarded-For`. The first line is without `proxy_headers=False`, and the second is with it:

```text
401 401 401 401 401 401 401
401 401 401 401 401 429 429
```

The checker starts the portal in its own way, so it does not see this line. Stage 0.3 has a test for it. The commands of this module were run on Linux.

## Common errors

"no such table: tries" in the terminal: you did not delete the folder `data`. Counting only after a wrong answer: many requests at the same moment pass before the first count. Counting in a variable of the program: a restart forgets it, and two copies of the program count apart. Behind a real proxy, `proxy_headers=False` gives every visitor the address of the proxy: there, trust the header only when it comes from the address of that proxy.

## Safety

Six guesses are enough to prove that there is no limit. Never do this to a login that is not yours: you may lock out real people, and the owner sees an attack. The table keeps names and addresses, which are personal data, so it deletes them after 15 minutes.

## Guided activity

1. Predict what the test shows if you remove the line `db.commit()` of `count_try`. Then try it, and put the line back.
2. A colleague prefers to count by name alone, with `address = ""` in both functions. The checker accepts it. Write the test that catches the problem. An attacker at another address is `TestClient(portal, base_url="http://127.0.0.1", client=("127.0.0.2", 50000))`, with `from fastapi.testclient import TestClient` at the top.
3. About how many guesses per hour can one address make against Ana? And 100 addresses? What does your limit see when one machine tries one password against 1000 names? Propose one more measure and say what it costs.

Compare with the [answer](../answers/README.md#limiting-password-guesses).

## Summary

Count each try before you check it, by name and address together, save the count even when the login fails, and say how long to wait. The limit slows down one machine against one person. Good passwords and a second factor must stop the rest.

## Navigation

[Guide](../../../README.md) · [Next: Passwords People Can Use](../passwords-people-can-use/README.md)

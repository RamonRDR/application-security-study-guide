# A Second Factor

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Add time-based codes to the login and explain which attacks still pass

## Prerequisites

[Safe Password Reset](../safe-password-reset/README.md).

## Concepts

Ana used the same password on another site, and that site leaked. Now somebody types it in Stockgate at the first try. The limit of guesses sees one login, and it is correct. A password proves only that someone knows it.

A second factor asks for something of another kind: here, something that Ana has. Her phone and the portal share a secret. Every 30 seconds, both calculate the same six digits from the secret and the time. This is TOTP, of [RFC 6238](https://datatracker.ietf.org/doc/html/rfc6238), and no message travels between them.

Four decisions make it work:

- **Clocks differ.** The portal accepts the current step and its two neighbors.
- **Each step works once.** Whoever sees the code over the shoulder of Ana cannot use it after her. The standard requires it.
- **Six digits need a limit.** The five tries of the first lesson count here too.
- **One form, one answer.** If the portal said "now the code", it would confirm to the attacker that the password is right.

Some attacks still pass. A false page can ask Ana for the password and the code, and use both at that moment. The code does not know which page asked for it. A stolen session does not need any login. Passkeys resist the false page: the browser ties each key to the address of the real site and does not offer it to another one. NIST calls this phishing resistance, and says that typed codes [do not have it](https://pages.nist.gov/800-63-4/sp800-63b/authenticators).

## Examples

Create `app/codes.py`:

```python
"""Codes that change every 30 seconds, as in RFC 6238. The phone and the portal know the same secret."""
import base64
import hashlib
import hmac
import secrets
import sqlite3

from app import clock

STEP = 30


def new_secret() -> str:
    return base64.b32encode(secrets.token_bytes(20)).decode()


def code_at(secret: str, step: int) -> str:
    """The six digits of one step of 30 seconds."""
    # The standard and the applications of the phones use SHA-1 here. Its known weakness does not affect HMAC.
    digest = hmac.digest(base64.b32decode(secret), step.to_bytes(8), hashlib.sha1)
    start = digest[-1] & 15
    return f"{(int.from_bytes(digest[start:start + 4]) & 0x7FFFFFFF) % 1_000_000:06}"


def use_code(db: sqlite3.Connection, person: int, secret: str, code: str) -> bool:
    """Accept the current step and its two neighbors, because clocks differ. Each step works only once."""
    current = clock.now() // STEP
    for step in (current - 1, current, current + 1):
        if hmac.compare_digest(code_at(secret, step).encode(), code.encode()):
            changed = db.execute("UPDATE people SET last_step = ? WHERE id = ? AND last_step < ?", (step, person, step))
            return changed.rowcount == 1
    return False
```

In `app/access.py`, import `use_code`, and change the beginning of `login`, until the line `raise`:

```python
from app.codes import use_code


@router.post("/login")
def login(request: Request, db: Database, name: Annotated[str, Form(max_length=100)],
          password: Annotated[str, Form()], code: Annotated[str, Form(max_length=10)] = "") -> Response:
    count_try(db, request, name)
    person = db.execute("SELECT * FROM people WHERE name = ? AND password = ?",
                        (name, hash_password(password))).fetchone()
    # One answer for every mistake, so that nobody learns which part was right.
    if person is None or (person["second_factor"] and not use_code(db, person["id"], person["second_factor"], code)):
        raise HTTPException(401, "Wrong name, password or code")
```

The pages that turn it on and off are ready in stage 0.3. Read them and copy them:

```bash
cp ../application-security-study-guide/stockgate/0.3/app/second_factor.py app/
cp ../application-security-study-guide/stockgate/0.3/app/templates/second_factor.html app/templates/
cp ../application-security-study-guide/stockgate/0.3/app/templates/login.html app/templates/
cp ../application-security-study-guide/stockgate/0.3/app/templates/base.html app/templates/
```

In `app/database.py`, the table `people` has three new columns, and `prepare` names the ones that it fills:

```sql
CREATE TABLE people (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, company TEXT NOT NULL,
                     role TEXT NOT NULL, phone TEXT NOT NULL, greeting TEXT NOT NULL, password TEXT NOT NULL,
                     second_factor TEXT, new_second_factor TEXT, last_step INTEGER NOT NULL DEFAULT 0);
```

```python
        connection.executemany("INSERT INTO people (id, name, company, role, phone, greeting, password)"
                               " VALUES (?, ?, ?, ?, ?, ?, ?)", people)
```

In `app/main.py`, import `second_factor` together with the other modules of `app` and add it to the list of routers:

```python
    for module in (access, second_factor, people, orders, partners):
```

Delete the folder `data`, start the portal, open "Second factor" as Ana and press "Start". You may type the secret in an application of codes. Without a phone, this command, in another terminal, does the work of one, with your secret in the place of `SECRET`:

```bash
python -c "import time; from app.codes import code_at; print(code_at('SECRET', int(time.time()) // 30))"
```

## Expected results

After turning it on, we sent five logins as Ana to the running portal: the right password with the code that had just turned it on, without a code, a wrong password, and, 31 seconds later, the right password with a new code, twice. This is the status of each one:

```text
401 401 401 303 401
```

The four refusals have the same text, `Wrong name, password or code`. The first and the last are codes already used. Now the whole module:

```bash
python ../application-security-study-guide/practice/check.py M03
```

```text
5 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

## Common errors

Turning it on before the person proves that the phone has the secret: one mistake and the account is closed. Letting a session turn it off without a code: a stolen cookie removes the protection. Accepting many steps "to help": each one gives another chance to a guess. A code that never works: check the clock of the machine.

## Safety

The portal must read the secret to calculate, so it cannot store only a hash. A copy of the database reveals it, and that is a reason to protect the file. The command above leaves the secret in the history of the terminal: use only one of the practice.

## Guided activity

1. Say if each attack still passes, and why: (a) the password leaked from another site; (b) someone reads the code over the shoulder of Ana and uses it 10 seconds after her login; (c) a false page asks for the password and the code and uses them at once; (d) someone copies the session cookie from an open computer; (e) someone takes over the mailbox of Ana and uses the reset.
2. Ana loses her phone. What can she do in this portal? Propose two ways of recovery, and say how an attacker would try to use each one.
3. Compare your work with the stage: copy `tests/test_identity.py` from `stockgate/0.3/tests` to your folder `tests` and run all the tests. One fails. Which one, and does it show a flaw of your portal?

Compare with the [answer](../answers/README.md#a-second-factor).

## Summary

A second factor stops whoever has only the password. Give each code one use, a short life and a limit, and one answer for every mistake. It does not stop a false page that acts at once, or a stolen session. Passkeys stop the first, and the care with sessions limits the second.

## Navigation

[Guide](../../../README.md) · [Previous: Safe Password Reset](../safe-password-reset/README.md) · [Next: Common Mistakes with JWT](../mistakes-with-jwt/README.md)

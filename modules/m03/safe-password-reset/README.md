# Safe Password Reset

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Build a reset with a random code that expires, works once and reveals nothing

## Prerequisites

[Ending a Session](../ending-a-session/README.md).

## Concepts

"I forgot my password" is a second login. Whoever has the code enters without the password, so the code deserves the same care. In Stockgate the codes are also 1, 2, 3. Ana asks for a code for herself and receives 1. Then she asks for one in the name of Carla, and knows without seeing it that it is 2.

A random code closes that door, and a good reset has more rules. Each one answers a question:

| What if | Rule |
|---|---|
| Someone tries to guess the code? | 256 random bits, as in the session |
| Someone reads a copy of the database? | Only the hash is stored |
| Someone finds an old message? | It works for 15 minutes and once, and a new code cancels the old one |
| Someone wants to know who has an account? | The answer is the same for every name |
| Someone fills the mailbox of Ana? | A limit of requests by name and address |
| It was not Ana who changed it? | A message warns her, and every session ends |

The reset also does not log in by itself. The person goes to the login page and passes through all its checks, including the second factor of the next lesson.

## Examples

The proof, in `tests/test_security.py`. The first two functions are helpers:

```python
def ask_for_a_code(visitor, ana):
    visitor.post("/forgot", data={"name": "ana"})
    return ana.get("/mail").text.split("Your reset code is ")[-1].split("<")[0]


def change(visitor, code, password="blue pallets sing"):
    return visitor.post("/reset", data={"code": code, "password": password}).status_code


def test_the_code_of_carla_cannot_be_guessed(visitor, log_in):
    own = ask_for_a_code(visitor, log_in("ana"))
    visitor.post("/forgot", data={"name": "carla"})
    following = str(int(own) + 1) if own.isdigit() else "2"
    assert change(visitor, following) == 400


def test_the_code_expires(visitor, log_in, moving):
    code = ask_for_a_code(visitor, log_in("ana"))
    moving.time += 15 * 60
    assert change(visitor, code) == 400
```

In `app/database.py`, the table changes:

```sql
CREATE TABLE reset_codes (code TEXT PRIMARY KEY, person INTEGER NOT NULL REFERENCES people,
                          expires INTEGER NOT NULL);
```

In `app/access.py`, change the imports and replace the two functions:

```python
import secrets
from app import clock, sessions

RESET_LASTS = 15 * 60


@router.post("/forgot")
def forgot(request: Request, db: Database, name: Annotated[str, Form(max_length=100)]) -> Response:
    # Without a limit, anyone could fill the mailbox of another person.
    count_try(db, request, "reset of " + name)
    person = db.execute("SELECT * FROM people WHERE name = ?", (name,)).fetchone()
    if person is not None:
        code = secrets.token_urlsafe(32)
        db.execute("DELETE FROM reset_codes WHERE person = ?", (person["id"],))
        db.execute("INSERT INTO reset_codes (code, person, expires) VALUES (?, ?, ?)",
                   (sessions.hash_token(code), person["id"], clock.now() + RESET_LASTS))
        db.execute("INSERT INTO mail (person, text) VALUES (?, ?)", (person["id"], f"Your reset code is {code}"))
    # The answer is the same for a name that does not exist.
    return go_to("/reset")


@router.post("/reset")
def reset(db: Database, code: Annotated[str, Form(max_length=100)], password: Annotated[str, Form()]) -> Response:
    # Deleting and reading in one command: two requests at the same time cannot use the same code.
    found = db.execute("DELETE FROM reset_codes WHERE code = ? AND expires > ? RETURNING person",
                       (sessions.hash_token(code), clock.now())).fetchone()
    if found is None:
        raise HTTPException(400, "Unknown or expired code")
    person = db.execute("SELECT * FROM people WHERE id = ?", (found["person"],)).fetchone()
    problem = problem_with(password, person["name"])
    if problem is not None:
        # An error saves nothing, so the code still works for another password.
        raise HTTPException(422, problem)
    db.execute("UPDATE people SET password = ? WHERE id = ?", (hash_password(password), person["id"]))
    db.execute("INSERT INTO mail (person, text) VALUES (?, ?)", (person["id"], "Your password was changed"))
    # Whoever was inside with the old password goes out.
    sessions.end_all(db, person["id"])
    return go_to("/login")
```

Delete the folder `data`, run the tests and ask the checker about `predictable-reset-code`.

## Expected results

Before the fix, the code `2` changes the password of Carla, and a code never gets old:

```text
E       AssertionError: assert 200 == 400
E        +  where 200 = change(<starlette.testclient.TestClient object at 0x7f6921a3cc80>, '2')
```

After it, the two tests pass, and the checker reports:

```text
1 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

Notice the 422 of a weak password. The code was already deleted by the first command, but the error undoes the whole request, so the person can try again with the same code. The transaction that threw away your count of guesses in the first lesson helps you here.

## Common errors

"This name does not exist": helpful to Ana, and to whoever makes a list of accounts. The same words with a different time: if only a real name waits for an email to be sent, the delay gives the answer. Send it later, outside the request. Reading the code first and deleting it afterwards: two requests at the same moment may both read it. Security questions, such as the name of a pet: other people know the answers.

## Safety

The mailbox of Stockgate is a page of the portal, so nothing is sent to anyone. Never test the reset of a real service with the name of another person: that person receives a message that looks like an attack, because it is one.

## Guided activity

1. Write three tests: the code works once, a weak password does not waste it, and `ana` and `nobody` receive the same answers in six requests to `/forgot`.
2. Review this design of another team. Find at least five problems, and say what someone could do with each one:

```text
1. The person types the email. If it is unknown, the page says "We do not know this email".
2. The service sends a code of 6 digits, valid for 24 hours. The form accepts any number of tries.
3. The log has the line "reset code 482913 sent to ana@example.com".
4. With the right code, the person chooses a password and is logged in at once.
5. The other sessions stay open, so that nobody loses work.
```

3. Your form `/reset` has no limit of tries, on purpose. Why is it acceptable here, and not in the design above?

Compare with the [answer](../answers/README.md#safe-password-reset).

## Summary

Treat the reset as a login. The code is random, stored as a hash, short in time and used once. The answer says nothing about who exists. At the end, the sessions close, the person is warned, and the login does its normal work.

## Navigation

[Guide](../../../README.md) · [Previous: Ending a Session](../ending-a-session/README.md) · [Next: A Second Factor](../a-second-factor/README.md)

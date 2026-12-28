# Ending a Session

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

End a session on the server at logout, on expiry and after a password change

## Prerequisites

[Protecting the Session Cookie](../protecting-the-session-cookie/README.md).

## Concepts

Ana clicks "Log out" on a shared computer. The portal tells the browser to delete the cookie, and the login page appears. On the server, nothing changed: the session is still a row in the table. If someone had copied the cookie before, it still opens the portal, and there is no button that Ana can press to stop it.

A session ends when the server refuses it. It should happen in four cases:

- **The person asks.** The logout deletes the row of this browser. "Log out everywhere" deletes all the rows of the person, for a lost phone.
- **Nobody uses it.** After 30 minutes without a request, it stops working. This protects the computer that was left open.
- **It is too old.** After 8 hours it ends, even in use. Without this limit, a thief who sends one request every few minutes keeps it forever.
- **The password changed.** The person may have changed it because someone else was inside. Changing the lock and leaving the visitor in the room does not help.

The times are a choice of the business, not a law. Shorter times protect more and annoy more: a bank may use minutes, and a site of recipes may use weeks.

## Examples

A test cannot wait for 30 minutes. It replaces `clock.now` with a clock that moves by hand. Add this to `tests/test_security.py`, with the two imports at the top:

```python
import pytest
from app import clock


@pytest.fixture
def moving(monkeypatch):
    class Clock:
        time = 1_800_000_000

    monkeypatch.setattr(clock, "now", lambda: Clock.time)
    return Clock


def test_logout_ends_a_copy_of_the_cookie(portal, log_in):
    ana = log_in("ana")
    copy = with_cookie(portal, ana.cookies["stockgate_session"])
    ana.post("/logout")
    assert copy.get("/orders").status_code == 401


def test_an_idle_session_ends(log_in, moving):
    ana = log_in("ana")
    moving.time += 30 * 60
    assert ana.get("/orders").status_code == 401
```

In `app/database.py`, a session now remembers when it started and when it was last seen:

```sql
CREATE TABLE sessions (id TEXT PRIMARY KEY, person INTEGER NOT NULL REFERENCES people,
                       started INTEGER NOT NULL, seen INTEGER NOT NULL);
```

In `app/sessions.py`, add the two limits below `COOKIE`, replace `find_person` and add `end_all`:

```python
IDLE = 30 * 60
LONGEST = 8 * 60 * 60


def find_person(db: sqlite3.Connection, request: Request) -> sqlite3.Row | None:
    """Return the person of a session that is still valid."""
    now = clock.now()
    session = hash_token(request.cookies.get(COOKIE, ""))
    person: sqlite3.Row | None = db.execute(
        "SELECT people.* FROM sessions JOIN people ON people.id = sessions.person"
        " WHERE sessions.id = ? AND sessions.seen > ? AND sessions.started > ?",
        (session, now - IDLE, now - LONGEST)).fetchone()
    if person is not None:
        db.execute("UPDATE sessions SET seen = ? WHERE id = ?", (now, session))
    return person


def end_all(db: sqlite3.Connection, person: int) -> None:
    db.execute("DELETE FROM sessions WHERE person = ?", (person,))
```

In `start`, the `INSERT` fills the two new columns:

```python
    db.execute("INSERT INTO sessions (id, person, started, seen) VALUES (?, ?, ?, ?)",
               (hash_token(token), person, clock.now(), clock.now()))
```

In `app/access.py`, replace `logout` and add its larger sister:

```python
@router.post("/logout")
def logout(request: Request, db: Database) -> Response:
    sessions.end(db, request)
    response = go_to("/login")
    response.delete_cookie(sessions.COOKIE)
    return response


@router.post("/logout/everywhere")
def logout_everywhere(db: Database, person: Person) -> Response:
    sessions.end_all(db, person["id"])
    response = go_to("/login")
    response.delete_cookie(sessions.COOKIE)
    return response
```

In `reset`, put this line just before the last `return`:

```python
    sessions.end_all(db, person["id"])
```

In `app/templates/base.html`, add the button below the one of the logout:

```html
    <form method="post" action="/logout/everywhere"><button>Log out everywhere</button></form>
```

Delete the folder `data`, run the tests and ask the checker about `session-survives-the-logout`.

## Expected results

Before the fix, the two tests fail for the same reason, a session that the server still accepts:

```text
FAILED tests/test_security.py::test_logout_ends_a_copy_of_the_cookie - Assert...
FAILED tests/test_security.py::test_an_idle_session_ends - AssertionError: as...
```

After it, they pass, and the checker finds no problem. The test of 30 minutes takes a fraction of a second.

## Common errors

Emptying the cookie in another way, such as `max_age=0`: it is still an order to the browser, and the copy is somewhere else. Writing the time limit in the cookie: the visitor controls it. Renewing `started` at each request: the 8 hours never arrive. Forgetting the old rows: an expired session does not work, but its row stays in the table. A real service deletes them from time to time.

## Safety

When you copy a cookie to test the logout, use your own session of the practice. In a real incident, "log out everywhere" is one of the first actions: it takes the attacker out while you look for the cause.

## Guided activity

1. Write a test for the total limit: Ana opens `/orders` every 20 minutes for 8 hours. Before you run it, write the list of answers that you expect.
2. Write a test for "Log out everywhere": Ana has two sessions, and Bruno has one. Who has to log in again?
3. Predict: Ana opens only `/orders/999`, which answers 404, every 10 minutes. What does she receive at the third time? Look at the function `database`, in `app/database.py`, before you answer.

Compare with the [answer](../answers/README.md#ending-a-session).

## Summary

The cookie is a copy of the key, and the lock is on the server. End the session there: at the logout, after a time without use, after a total time and when the password changes. Test the time with a clock that you move.

## Navigation

[Guide](../../../README.md) · [Previous: Protecting the Session Cookie](../protecting-the-session-cookie/README.md) · [Next: Safe Password Reset](../safe-password-reset/README.md)

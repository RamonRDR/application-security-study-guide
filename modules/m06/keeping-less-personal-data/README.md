# Keeping Less Personal Data

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Decide which personal data to keep, for how long and who may see it

## Prerequisites

[A Secret in the History](../a-secret-in-the-history/README.md). Go back to `my-stockgate`. Do **not** delete the folder `data`.

## Concepts

The strongest protection for a piece of data is not to have it. Nobody copies a letter that was deleted last month. Every defense of this guide can fail one day, and what was in the database on that day decides the size of the damage.

Personal data is any information about a person who can be identified. For each one, ask four questions: what is it for, who needs to see it, until when, and what happens after that. Part of the answers for the portal:

| Data | What for | Who sees it | Until when |
|---|---|---|---|
| Names and addresses in `tries` | Slow down guesses | Nobody, in the pages | 15 minutes |
| Hours of use in `sessions` | Know who is inside | Nobody, in the pages | 8 hours at most |
| Letters in `mail` | Tell a person something | Only that person | 30 days, our choice |

Today the last column is only a wish. An expired session does not open the portal, but its row stays, and it tells when Ana worked. The letters stay forever and do not even have a date. A time limit that no code applies does not exist.

Laws ask for this too. The [LGPD](https://planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/L13709compilado.htm) of Brazil (articles 6, 15 and 16) and the [GDPR](https://eur-lex.europa.eu/eli/reg/2016/679/oj) of the European Union (article 5) ask for a clear purpose, only the data that it needs and an end. They also have cases in which data must be kept. This lesson is about code and is not legal advice: the times of a real service are decided with whoever answers for this in the company.

## Examples

The proof, in `tests/test_security.py`. The clock `moving` is from M03, and `count_rows` counts the rows of four tables:

```python
def count_rows(portal):
    with closing(connect(portal.state.folder)) as db:
        return [db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                for table in ("sessions", "tries", "reset_codes", "mail")]


def test_old_data_is_deleted_at_the_next_login(portal, visitor, log_in, moving):
    log_in("ana")
    visitor.post("/forgot", data={"name": "ana"})
    moving.time += 31 * 24 * 60 * 60
    log_in("bruno")
    assert count_rows(portal) == [1, 0, 0, 0]
```

In `app/database.py`, a letter now has a date. Change the table in `TABLES`, and `FORMAT` to 5:

```sql
CREATE TABLE mail (id INTEGER PRIMARY KEY, person INTEGER NOT NULL REFERENCES people, text TEXT NOT NULL,
                   at INTEGER NOT NULL);
```

Your data already has letters, so `upgrade` learns one more step. Add `from app import clock` at the top, and this part just before `if version != FORMAT`:

```python
        if version == 4:
            # Nobody knows the date of the old letters, so their 30 days start now.
            connection.execute(f"ALTER TABLE mail ADD COLUMN at INTEGER NOT NULL DEFAULT {clock.now()}")
            version = 5
```

Create `app/retention.py`:

```python
"""Data that has no use any more is deleted. What the portal does not keep, nobody can copy."""
import sqlite3

from app import clock, limits, sessions

LETTERS_LAST = 30 * 24 * 60 * 60


def delete_old(db: sqlite3.Connection) -> None:
    """Run at each login. A real service with many people would do it at a fixed hour."""
    now = clock.now()
    db.execute("DELETE FROM sessions WHERE seen <= ? OR started <= ?", (now - sessions.IDLE, now - sessions.LONGEST))
    db.execute("DELETE FROM tries WHERE at <= ?", (now - limits.WINDOW,))
    db.execute("DELETE FROM reset_codes WHERE expires <= ?", (now,))
    db.execute("DELETE FROM mail WHERE at <= ?", (now - LETTERS_LAST,))
```

In `app/access.py`, add `from app.retention import delete_old`, and call it in `login`, just before `response = go_to("/orders")`:

```python
    delete_old(db)
```

The two places that write a letter now write its date. The first is in `forgot`, and the second in `reset`:

```python
        db.execute("INSERT INTO mail (person, text, at) VALUES (?, ?, ?)",
                   (person["id"], f"Your reset code is {code}", clock.now()))
```

```python
    db.execute("INSERT INTO mail (person, text, at) VALUES (?, ?, ?)",
               (person["id"], "Your password was changed", clock.now()))
```

Your test `test_an_old_password_is_protected_before_the_login` builds data of an earlier stage, and there the letters had no date. Add this line to it, above the one of `PRAGMA user_version = 3`:

```python
        db.execute("ALTER TABLE mail DROP COLUMN at")
```

Run the tests, start the portal with your old data and check the module:

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py M06
```

## Expected results

Before the fix, the old session, the old code and the letter are still there:

```text
E       assert [2, 0, 1, 1] == [1, 0, 0, 0]
```

After it, only the new session of Bruno stays, and the checker accepts the module:

```text
2 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

Stage 0.6, which comes after M07, has the complete solution of both modules.

## Common errors

"duplicate column name: at": the upgrade ran on data that already has the date, probably in the test that you had to change. "NOT NULL constraint failed: mail.at": one of the two places does not write the date. Changing the first step of `upgrade` instead of adding another: your data already passed through it. Keeping everything "because it may be useful one day": this is not a purpose, and one day someone copies it.

## Safety

Deleting is hard to undo. In a real service, first count what the command would delete, and look at some rows. And a deleted row may still exist in the free space of the file, in the backups and in the logs, so each of them needs its own time limit.

## Guided activity

1. Continue the table with four more lines: the phone, the comments, the documents of an order and the secret of the second factor. Read the templates to know who sees each one. Mark at least one thing that you would change.
2. The test of the lesson would also pass with a function that deletes every letter. Write the test that catches it: after 29 days, the letter is still there.
3. Ana leaves Serra Azul. Say what you delete on that day, what you keep and why, and what breaks if you simply delete the row of Ana in `people`.

Compare with the [answer](../answers/README.md#keeping-less-personal-data).

## Summary

For each piece of personal data, write what it is for, who sees it and until when. Then write the code that deletes it on time, and a test that moves the clock. Remember the copies. The data that you do not have does not leak.

## Navigation

[Guide](../../../README.md) · [Previous: A Secret in the History](../a-secret-in-the-history/README.md)

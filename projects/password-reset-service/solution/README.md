# Password Reset Service: solution

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Files

`ask` only writes the name in a queue. `deliver` decides everything about the person, after the answer.

[`app/database.py`](../../../practice/m09/password-reset-service/answer/app/database.py)

```diff
@@ -1,3 +1,3 @@
-"""The database and its invented people. This file has parts missing on purpose: the tables of the reset."""
+"""The database and its invented people."""
 import sqlite3
 from collections.abc import Iterator
@@ -12,4 +12,8 @@
 CREATE TABLE people (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, password TEXT NOT NULL);
 CREATE TABLE sessions (token TEXT PRIMARY KEY, person INTEGER NOT NULL REFERENCES people);
+-- The names that somebody typed, until the work after the answer looks at them.
+CREATE TABLE asked (name TEXT NOT NULL);
+CREATE TABLE links (hash TEXT PRIMARY KEY, person INTEGER NOT NULL REFERENCES people, expires REAL NOT NULL);
+CREATE TABLE wrong_links (address TEXT NOT NULL, at REAL NOT NULL);
 """
 # Passwords only for practice.
```

[`app/reset.py`](../../../practice/m09/password-reset-service/answer/app/reset.py)

```diff
@@ -1,3 +1,9 @@
-"""The password reset. Its parts are missing on purpose: write them."""
+"""The password reset: a link that lasts little, works once and never reaches the database.
+
+A new request does not cancel the links that were already sent. Otherwise anyone who knows a name could cancel
+the link of its owner again and again.
+"""
+import hashlib
+import secrets
 import sqlite3
 
@@ -5,7 +11,12 @@
 from pydantic import BaseModel, Field
 
-from app import database
+from app import database, passwords
 from app.database import Database
 from app.outbox import Outbox
+
+LASTS = 30 * 60
+# The links that still work are the ones that count. So who receives no new link always has one that works.
+MOST_LINKS = 3
+MOST_WRONG, WINDOW = 10, 15 * 60
 
 router = APIRouter()
@@ -17,11 +28,41 @@
 
 
+class Link(BaseModel):
+    token: str = Field(max_length=100)
+
+
+class NewPassword(Link):
+    password: str = Field(min_length=passwords.SHORTEST, max_length=200)
+
+
+def hashed(token: str) -> str:
+    # The token has 256 random bits, so a fast hash is enough. A password needs a slow one.
+    return hashlib.sha256(token.encode()).hexdigest()
+
+
 def ask(db: sqlite3.Connection, name: str) -> None:
-    """Write down that somebody asked for a link. Every name causes the same work."""
-    raise HTTPException(501, "Not written yet")
+    """Write down that somebody asked for a link. It does not look for the name, so every name causes the same work."""
+    db.execute("INSERT INTO asked (name) VALUES (?)", (name,))
+    db.commit()
 
 
 def deliver(db: sqlite3.Connection, outbox: Outbox, now: float) -> None:
     """Send the links that were asked for. It runs after the answer, so nobody can measure it."""
+    asked = [row["name"] for row in db.execute("DELETE FROM asked RETURNING name").fetchall()]
+    db.execute("DELETE FROM links WHERE expires <= ?", (now,))
+    messages = []
+    for name in asked:
+        person = db.execute("SELECT id FROM people WHERE name = ?", (name,)).fetchone()
+        if person is None:
+            continue
+        if db.execute("SELECT COUNT(*) FROM links WHERE person = ?", (person["id"],)).fetchone()[0] >= MOST_LINKS:
+            continue
+        token = secrets.token_urlsafe(32)
+        db.execute("INSERT INTO links (hash, person, expires) VALUES (?, ?, ?)", (hashed(token), person["id"], now + LASTS))
+        messages.append((name, token))
+    # First saved, then sent: a link that arrives always works.
+    db.commit()
+    for name, token in messages:
+        outbox.send_link(name, token)
 
 
@@ -35,4 +76,22 @@
 
 
+def person_of(request: Request, db: sqlite3.Connection, token: str) -> sqlite3.Row:
+    """The person and the end of this link. A wrong one is counted for the address that sent it, and never for a person."""
+    now, address = request.app.state.clock(), request.client.host if request.client else ""
+    db.execute("DELETE FROM wrong_links WHERE at <= ?", (now - WINDOW,))
+    wrong, first = db.execute("SELECT COUNT(*), MIN(at) FROM wrong_links WHERE address = ?", (address,)).fetchone()
+    if wrong >= MOST_WRONG:
+        raise HTTPException(429, "Too many wrong links. Wait and try again", {"Retry-After": str(int(first + WINDOW - now) + 1)})
+    found: sqlite3.Row | None = db.execute(
+        "SELECT people.id, name, expires FROM links JOIN people ON person = people.id WHERE hash = ? AND expires > ?",
+        (hashed(token), now)).fetchone()
+    if found is None:
+        db.execute("INSERT INTO wrong_links (address, at) VALUES (?, ?)", (address, now))
+        db.commit()
+        raise HTTPException(400, "Unknown or expired link")
+    db.rollback()
+    return found
+
+
 @router.post("/reset/request", status_code=202)
 def request_link(request: Request, db: Database, body: Name, later: BackgroundTasks) -> dict[str, str]:
@@ -42,3 +101,21 @@
 
 
-# Missing: POST /reset/confirm and POST /reset/password.
+@router.post("/reset/confirm")
+def confirm(request: Request, db: Database, body: Link) -> dict[str, int]:
+    """For the page, before it shows the form. The link still works after this."""
+    return {"seconds": int(person_of(request, db, body.token)["expires"] - request.app.state.clock())}
+
+
+@router.post("/reset/password", status_code=204)
+def change_password(request: Request, db: Database, body: NewPassword) -> None:
+    person = person_of(request, db, body.token)
+    # The slow part comes before the first change, so the database is not locked while it runs.
+    password = passwords.make(body.password, request.app.state.cost)
+    # Deleting and asking in one command: two requests with the same link cannot both pass.
+    if db.execute("DELETE FROM links WHERE hash = ?", (hashed(body.token),)).rowcount != 1:
+        raise HTTPException(400, "Unknown or expired link")
+    db.execute("DELETE FROM links WHERE person = ?", (person["id"],))
+    db.execute("DELETE FROM sessions WHERE person = ?", (person["id"],))
+    db.execute("UPDATE people SET password = ? WHERE id = ?", (password, person["id"]))
+    db.commit()
+    request.app.state.outbox.send_warning(person["name"])
```

## Verification

We ran the solution on Linux. The two names receive the same, and only one message leaves:

```text
POST /reset/request {"name":"ines"}      202 {"message":"If this name exists, a link is on its way"}
POST /reset/request {"name":"nobody"}    202 {"message":"If this name exists, a link is on its way"}
outbox: {"to": "ines", "kind": "reset", "link": "http://127.0.0.1:8010/reset#SQ6k_brPZ_..."}
```

Then the link, in this order: a look, a short password, a good one, and the same request again:

```text
POST /reset/confirm     200 {"seconds":1799}
POST /reset/password    422
POST /reset/password    204
POST /reset/password    400 {"detail":"Unknown or expired link"}
outbox: {"to": "ines", "kind": "changed"}
```

The checker finds 18 problems in the start, because nothing is written, and none in the solution. One wrong idea is worth trying: let each new link cancel the last one, as the portal does. The checker answers with two tests, and one of them is `test_who_asks_in_the_name_of_someone_does_not_lock_the_owner_out`.

## Decisions

**Count the links that work, and not the messages.** A limit such as "three messages an hour" with links of 30 minutes has a hole: a stranger spends the three at the start, they end, and the owner waits for half an hour. Here a link counts while it works. When nothing more is sent, three good links are in the mailbox. The two numbers cannot disagree, because they are the same rows.

**A new link does not cancel the old ones.** The portal cancels, in [Safe Password Reset](../../../modules/m03/safe-password-reset/README.md), and it is a good choice there: fewer codes are open. Here strangers ask in the name of others, and each request would kill the link that the owner is about to click. The price is up to three open links, each with 256 random bits.

**A queue, and not a false work.** Another option looks for the person at once and, for an unknown name, does something that takes the same time. It is hard to keep equal: the next change forgets one of the sides. With the queue, the route does not know if the name exists, so it cannot tell.

**The hash first, the link after.** The password is hashed before the first change, because it is slow and the database would stay locked. Then `DELETE` decides: of two simultaneous requests, only one finds the row. The other receives 400 and changes nothing. We sent two at once 20 times, and it was always one 204 and one 400.

**Wrong links are counted by address.** With 256 bits nobody guesses, so this limit does not protect the token. It protects the service from useless work and gives a sign to who watches. It never counts for a person, because then a stranger could close a door again.

## What was left out

A real outbox can fail. Here the link is saved first and sent later, so a failure leaves a link that nobody received, and the person has to ask again. A real queue would try again. If the service stops between the answer and `deliver`, the name waits in `asked` until the next request. The login has no limit of tries, and the whole reset is only as safe as the mailbox.

## Extensions

1. The table `asked` receives a row for each one, and each call to `deliver` has more names to look for. The size of a name is already limited. Add a limit by address in front of the route, equal for every name, and a limit for the total of the queue. Above it, the honest answer is 503, for everyone, and not a silent 202.
2. It leaves the second factor as it is. The reset proves only that somebody reads the mailbox, and it does not log in, so the next login asks for the second factor as always. If the reset switched it off, the mailbox alone would open the account. Who lost the phone needs another way, with recovery codes or the office, and a warning by another channel.

---

[Guide](../../../README.md) · [Back to the project](../README.md)

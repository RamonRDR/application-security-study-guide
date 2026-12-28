# Inherited Service Review: solution

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Files

Read `review.md` first. The code closes its findings 1 to 6 and nothing else, because this is the plan: the other seven have a date.

[`app/access.py`](../../../practice/m09/inherited-service-review/answer/app/access.py)

```diff
@@ -1,3 +1,3 @@
-"""Who is asking. This file belongs to a service that is wrong on purpose."""
+"""Who is asking."""
 import base64
 import hashlib
@@ -9,20 +9,19 @@
 from fastapi import Depends, HTTPException, Request
 
-from app import settings
 from app.database import Database
 
 
-def sign(text: str) -> str:
-    return hmac.new(settings.KEY.encode(), text.encode(), hashlib.sha256).hexdigest()
+def sign(key: bytes, text: str) -> str:
+    return hmac.new(key, text.encode(), hashlib.sha256).hexdigest()
 
 
-def new_token(name: str) -> str:
+def new_token(key: bytes, name: str) -> str:
     text = base64.urlsafe_b64encode(f"{name}:{int(time.time())}".encode()).decode()
-    return text + "." + sign(text)
+    return text + "." + sign(key, text)
 
 
-def name_in(token: str) -> str | None:
+def name_in(key: bytes, token: str) -> str | None:
     text, _, signature = token.partition(".")
-    if not hmac.compare_digest(sign(text).encode(), signature.encode()):
+    if not hmac.compare_digest(sign(key, text).encode(), signature.encode()):
         return None
     return base64.urlsafe_b64decode(text).decode().split(":")[0]
@@ -30,8 +29,5 @@
 
 def who_asks(request: Request, db: Database) -> sqlite3.Row:
-    name = name_in(request.headers.get("authorization", "").removeprefix("Bearer "))
-    # The proxy of the single login runs on this machine and says who entered.
-    if request.client and request.client.host == "127.0.0.1":
-        name = request.headers.get("x-remote-member", name)
+    name = name_in(request.app.state.token_key, request.headers.get("authorization", "").removeprefix("Bearer "))
     member: sqlite3.Row | None = db.execute("SELECT * FROM members WHERE name = ?", (name,)).fetchone()
     if member is None:
```

[`app/bookings.py`](../../../practice/m09/inherited-service-review/answer/app/bookings.py)

```diff
@@ -1,3 +1,3 @@
-"""Who has each room, and when. This file belongs to a service that is wrong on purpose."""
+"""Who has each room, and when."""
 import logging
 import random
@@ -28,5 +28,7 @@
 def calendar(db: Database, member: Member, room: int, day: date) -> list[dict[str, str | int]]:
     """Every member sees which hours are taken, and by whom, to talk about a change."""
-    return [dict(row) for row in db.execute(ALL + " WHERE room = ? AND day = ? ORDER BY hour", (room, day.isoformat()))]
+    # The columns are listed. The code of the door is only for who booked.
+    return [{field: row[field] for field in ("id", "hour", "by", "company")}
+            for row in db.execute(ALL + " WHERE room = ? AND day = ? ORDER BY hour", (room, day.isoformat()))]
 
 
@@ -53,5 +55,6 @@
 def move(db: Database, member: Member, booking: int, body: Move) -> None:
     try:
-        done = db.execute("UPDATE bookings SET hour = ? WHERE id = ?", (body.hour, booking))
+        done = db.execute("UPDATE bookings SET hour = ? WHERE id = ? AND (member = ? OR ? = 'manager')",
+                          (body.hour, booking, member["id"], member["role"]))
     except sqlite3.IntegrityError:
         raise HTTPException(409, "This hour is taken") from None
```

[`app/invoices.py`](../../../practice/m09/inherited-service-review/answer/app/invoices.py)

```diff
@@ -1,3 +1,3 @@
-"""What each company pays. This file belongs to a service that is wrong on purpose."""
+"""What each company pays."""
 from fastapi import APIRouter, HTTPException
 
@@ -17,5 +17,6 @@
 @router.get("/invoices/{invoice}")
 def one(db: Database, member: Member, invoice: int) -> dict[str, str | int]:
-    row = db.execute("SELECT * FROM invoices WHERE id = ?", (invoice,)).fetchone()
+    row = db.execute("SELECT * FROM invoices WHERE id = ? AND (company = ? OR ? = 'manager')",
+                     (invoice, member["company"], member["role"])).fetchone()
     if row is None:
         raise HTTPException(404, "No such invoice")
```

[`app/main.py`](../../../practice/m09/inherited-service-review/answer/app/main.py)

```diff
@@ -1,3 +1,3 @@
-"""Puts the service together. This file belongs to a service that is wrong on purpose."""
+"""Puts the service together."""
 import traceback
 from pathlib import Path
@@ -6,5 +6,5 @@
 from fastapi.responses import JSONResponse
 
-from app import bookings, database, invoices, members, rooms
+from app import bookings, database, invoices, members, rooms, settings
 
 
@@ -13,4 +13,5 @@
     app = FastAPI()
     app.state.folder = folder
+    app.state.token_key = settings.token_key(folder)
     for part in (members, rooms, bookings, invoices):
         app.include_router(part.router)
```

[`app/members.py`](../../../practice/m09/inherited-service-review/answer/app/members.py)

```diff
@@ -1,5 +1,5 @@
-"""The login and the profile. This file belongs to a service that is wrong on purpose."""
-from fastapi import APIRouter, HTTPException
-from pydantic import BaseModel, ConfigDict
+"""The login and the profile."""
+from fastapi import APIRouter, HTTPException, Request
+from pydantic import BaseModel
 
 from app import access, passwords
@@ -16,11 +16,10 @@
 
 class Profile(BaseModel):
-    """The page sends only what changed. Extra fields stay, so that a new one needs no change here."""
-    model_config = ConfigDict(extra="allow")
+    """What a member may change. The role and the company belong to the manager, and any other field is left out."""
     phone: str | None = None
 
 
 @router.post("/login")
-def login(db: Database, body: Login) -> dict[str, str]:
+def login(request: Request, db: Database, body: Login) -> dict[str, str]:
     member = db.execute("SELECT * FROM members WHERE name = ?", (body.name,)).fetchone()
     if member is None:
@@ -28,5 +27,5 @@
     if not passwords.matches(body.password, member["password"]):
         raise HTTPException(401, "Wrong password")
-    return {"token": access.new_token(member["name"])}
+    return {"token": access.new_token(request.app.state.token_key, member["name"])}
 
 
@@ -38,9 +37,7 @@
 @router.patch("/members/me", status_code=204)
 def change_profile(db: Database, member: Member, body: Profile) -> None:
-    for field, value in body.model_dump(exclude_none=True).items():
-        # Only the columns of the table can enter the command.
-        if field in member.keys() and field not in ("id", "name", "password"):
-            db.execute(f"UPDATE members SET {field} = ? WHERE id = ?", (value, member["id"]))
-    db.commit()
+    if body.phone is not None:
+        db.execute("UPDATE members SET phone = ? WHERE id = ?", (body.phone, member["id"]))
+        db.commit()
 
 
```

[`app/settings.py`](../../../practice/m09/inherited-service-review/answer/app/settings.py)

```diff
@@ -1,5 +1,19 @@
-"""What changes from one machine to another. This file belongs to a service that is wrong on purpose."""
+"""What changes from one machine to another."""
 import os
+import secrets
+from pathlib import Path
 
-# The key of the tokens. Production has its own in the environment.
-KEY = os.environ.get("ROOMS_KEY", "rooms-secret")
+SHORTEST = 32
+
+
+def token_key(folder: Path) -> bytes:
+    """The key of the tokens: ROOMS_KEY, or one that this machine creates for itself. There is no key in the code."""
+    given = os.environ.get("ROOMS_KEY")
+    if given is not None:
+        if len(given) < SHORTEST:
+            raise ValueError("ROOMS_KEY needs %d characters or more" % SHORTEST)
+        return given.encode()
+    file = folder / "token.key"
+    if not file.exists():
+        file.write_bytes(secrets.token_hex(SHORTEST).encode())
+    return file.read_bytes()
```

[`review.md`](../../../practice/m09/inherited-service-review/answer/review.md)

```diff
@@ -1,24 +1,46 @@
 # Review of the rooms service
+
+Read and tried on one machine, with the invented data of the exercise. Every request below was sent to `http://127.0.0.1:8010`.
 
 ## Summary
 
-TODO: three or four sentences for a person who does not read code.
+Anyone who reaches this service can act as the manager, without a password. A member can also become the manager, read the invoices of other companies, open their rooms and move their bookings. These six findings are corrected in this version. Seven others stay open, each with a date, because they need another flaw or more time from the attacker. If production ran without `ROOMS_KEY`, every token of the past has to be seen as false.
 
 ## Findings, by risk
 
-TODO: one line for each finding, the most urgent first. "Proof" is a request and its answer, or the line of the code.
-
 | Number | Finding | Proof | Who can use it, and what they reach | Risk and reason | Decision |
 |---|---|---|---|---|---|
+| 1 | The service believes a header that says who entered | `GET /members` with `X-Remote-Member: rita` and no token: 200, with the phones of everyone | Anyone, when a proxy on the same machine passes the request on. Acts as any person | Very high: one header, no login, all the data | Removed. The single login ended in March |
+| 2 | The key of the tokens has a default in the code | A token of `rita` signed with the text of `app/settings.py`: 200, role `manager` | Whoever ever read the code, if `ROOMS_KEY` is missing. Acts as any person | Very high: nobody knows if production has the setting, and the service does not say it | Corrected. Without the setting, the machine creates a key |
+| 3 | The profile accepts any field | `PATCH /members/me` with `{"role": "manager"}`: 204, and then `GET /members` answers | Any member. Becomes the manager, or a member of another company | Very high: a login and one extra field | Corrected. Only the phone changes |
+| 4 | An invoice is shown to any member | `GET /invoices/2` as `ines`: the invoice of Vale | Any member. Reads what every company pays | High: the numbers are 1, 2, 3, and a reading cannot be undone | Corrected, with 404 |
+| 5 | The calendar delivers the code of the door | `GET /rooms/1/calendar?day=2026-10-05` as `ines`: `"door_code": "7350"` | Any member. Enters a room during the meeting of another company | High: it leaves the computer and opens a door | Corrected. The columns are listed |
+| 6 | Any member moves any booking | `PATCH /bookings/2` as `ines`: 204, and `tomas` finds another hour | Any member. Disturbs the work of others | High: easy, but it is noticed and can be undone | Corrected, with the rule that the cancellation already had |
+| 7 | A token never ends | `app/access.py` writes the time in the token and never reads it | Whoever finds an old token, also of a person who left | Medium: it needs a token first | Open, October 15 |
+| 8 | The login has no limit of tries | 200 wrong passwords in a row receive 401, and never 429 | Anyone, against one weak password | Medium: slow, and it depends on the password | Open, October 15 |
+| 9 | The passwords have a fast hash | One processor of this machine calculated about 1.8 million hashes in a second | Whoever has a copy of the database | Medium: it needs the copy first, and then most weak passwords fall | Open, October 30, changing each one at the next login |
+| 10 | The code of the door goes to the log | `ines booked room 2, door code 5882` | Whoever reads the logs | Medium: few people, but the logs are kept for longer than the booking | Open, October 8. It is one line |
+| 11 | The code of the door comes from `random` | `app/bookings.py`, function `book` | Someone who sees many codes and calculates the next ones | Low: it is hard, and four digits are few anyway | Open, October 8, together with 10 |
+| 12 | An error shows the code of the service | `GET /invoices/99999999999999999999`: 500, with paths and SQL | Any member. Learns how the service works | Low: it helps another attack and gives no data | Open, October 30. Support has to receive a number of the error in its place |
+| 13 | The login says if a name exists | `This member does not exist` for one name, `Wrong password` for another | Anyone | Low: it helps finding 8 | Open, October 15, together with 8 |
+
+Findings 1 to 3 come first because they give everything, to a stranger or to any member. Between 1 and 2, the first one works for sure, and the second depends on a setting. The order of 4 to 6 is by what cannot be undone.
 
 ## What looks wrong and is right
 
-TODO
+- The SQL of `app/rooms.py` is an f-string, and the scanner marks it. The visitor chooses only `name` or `seats`, and the text comes from the dictionary of the file.
+- The loop of `change_profile` also joined a column to the SQL. The names were compared with the columns of the table, so it was not an injection. The flaw was in which columns, and the scanner does not say that.
+- MD5 in `app/rooms.py` only says if a public list changed. Nobody wins anything with two equal values.
+- `random.choice` suggests a room for the public site. Guessing it is no problem.
+- `GET /rooms` has no login, because the public site uses it. It shows no booking.
+- The salt and the comparison of `app/passwords.py` are right. The note of the handover is half true: the salt is there, and the hash is still too fast.
 
 ## What stays open
 
-TODO: for each one, why it can wait, who accepts it and until when.
+Findings 7 to 13. The manager of the house accepted the dates in the table. Until October 15, somebody reads the refused logins of the service each morning. If one date is missed, the finding comes back to this table with a new reason, and does not disappear.
+
+Three actions are not in the code: ask production if `ROOMS_KEY` exists, and say to the members that they have to log in again after the change; look at the logs of the proxy for `X-Remote-Member` since March; and give new door codes to the bookings of the next days, because the old ones were readable.
 
 ## What this review did not look at
 
-TODO
+The packages and their versions, the machine, the proxy, the backups and the page of the public site. Nobody tried what happens when two requests arrive at the same moment. The invoices are written by another program, which was not read.
```

## Verification

We ran it on Linux. In the start, the first request has no token, and the others are of Ines:

```text
GET /members, X-Remote-Member: rita             200 [{"name":"ines", ...}, {"name":"rita", ...}, {"name":"tomas", ...}]
GET /invoices/2                                 200 {"id":2,"company":"Vale","month":"2026-08","amount":34000}
GET /rooms/1/calendar?day=2026-10-05            200 [... "door_code":"7350","by":"tomas","company":"Vale"}]
PATCH /bookings/2 {"hour":15}                   204
PATCH /members/me {"role":"manager"}            204
GET /members/me                                 200 {"name":"ines","company":"Serra","role":"manager", ...}
```

After the correction:

```text
GET /members, X-Remote-Member: rita             401 {"detail":"Log in first"}
GET /invoices/2                                 404 {"detail":"No such invoice"}
GET /rooms/1/calendar?day=2026-10-05            200 [... {"id":2,"hour":10,"by":"tomas","company":"Vale"}]
PATCH /bookings/2 {"hour":15}                   404 {"detail":"No such booking"}
PATCH /members/me {"role":"manager"}            204
GET /members/me                                 200 {"name":"ines","company":"Serra","role":"member", ...}
```

Bandit 1.9.4 gives four warnings in the start: two for SQL and two for `random`. None of them is one of the six worst flaws, and only one points at a real finding, the code of the door. The checker finds 8 problems in the start, with the document, and none in the solution.

## Decisions

**Remove the header, and do not protect it.** The notes say that the single login ended in March, so the best correction is less code. Rejected: accepting it only from a known address. Every request comes from `127.0.0.1` when a proxy is on the same machine, which is how the check looked right and protected nothing.

**Without a setting, a key of its own.** A new colleague can still start the service. The difference is that the key is made on the machine, and not in the code that everyone reads. If production needs two machines, both need the same `ROOMS_KEY`, and a short one stops the start. Rejected: a warning in the log, which nobody reads.

**A list of what may change.** The profile accepted every field, "so that a new one needs no change here". That sentence is the flaw. The model now has only the phone, and a new field asks someone to think.

**Small changes.** The rule of the cancellation was already right, so the move received the same one. A file with all the rules, as in the project of the orders, would be better in the end. In the first week, a small difference is easier to check, and the house can receive it today.

## What was left out

Seven findings stay open in the code, and `review.md` says until when. A different cut is possible: somebody may prefer to correct the code of the door in the log on the first day, because it is one line. What matters is that the choice is written. The review did not look at the packages, the machine or the program that writes the invoices.

## Extensions

1. Little, and it is better to say so. The service writes only the new bookings, without addresses and without refusals. An access log of the proxy, if there is one, shows the routes: requests to `/invoices/` with many numbers, or `PATCH /members/me` followed by `/members`. It rarely keeps the headers, so finding 1 may have left nothing. In the database, look for members with a role or a company that the house did not give. "We found no sign, and these are the places where we could not look" is an honest answer.
2. An example: the table of the roles, as a test. Each route appears with what a stranger, a member of another company and the manager receive. Four of the six worst flaws are wrong answers to this question, and no scanner asks it. A good answer names what the check would have found here, and accepts what it does not find: the default key, in this case.

---

[Guide](../../../README.md) · [Back to the project](../README.md)

# Challenges: answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## 1. The Price in the Request

[`app/main.py`](../../practice/m11/the-price-in-the-request/answer/app/main.py)

```diff
@@ -1,5 +1,5 @@
-"""Quotes of a small shop. This service has a defect on purpose."""
+"""Quotes of a small shop."""
 from fastapi import FastAPI, HTTPException
-from pydantic import BaseModel
+from pydantic import BaseModel, Field
 
 # The prices are in cents.
@@ -8,7 +8,7 @@
 
 class Line(BaseModel):
+    # The page of the shop still sends the price. This model leaves it out, so nothing here can use it.
     code: str
-    quantity: int
-    price: int
+    quantity: int = Field(ge=1, le=100)
 
 
@@ -31,4 +31,4 @@
         if line.code not in CATALOG:
             raise HTTPException(422, "Unknown product")
-        total += line.quantity * line.price
+        total += line.quantity * CATALOG[line.code][1]
     return {"total": total}
```

The service asked the visitor for a fact that it already had. The page showed the right price, but the page runs on the side of the visitor, and anyone can send another number. The best repair does not compare the two prices: it stops reading the one of the request, so no later line can use it by mistake.

The quantity is different, because only the visitor knows it. There, the service needs a rule: with a negative quantity, one line paid for another. To notice this kind of flaw, take each field of a request and ask who should decide it.

The checker does not see the rest of the business. It does not know if 100 is a good limit, if two lines may have the same product, or what happens when the catalog changes between the quote and the order.

## 2. The Login That Leaves

[`app/main.py`](../../practice/m11/the-login-that-leaves/answer/app/main.py)

```diff
@@ -1,3 +1,4 @@
-"""The site of a public library: the login and the loans of a reader. This service has a defect on purpose."""
+"""The site of a public library: the login and the loans of a reader."""
+import re
 import secrets
 from typing import Annotated
@@ -10,4 +11,6 @@
 CARDS = {"4417": "Marta", "4418": "Jonas"}
 HOME = "/loans"
+# A path of this site: one slash, then anything except another slash. A browser reads "\" as "/" and ignores tabs.
+OUR_PATH = re.compile(r"/(?![/\\])[^\\\x00-\x20\x7f]*")
 PAGES = Environment(autoescape=True)
 LOGIN = PAGES.from_string("""<!doctype html><title>Rowan Library</title>
@@ -18,4 +21,9 @@
 PAGE = PAGES.from_string("""<!doctype html><title>Rowan Library</title>
 <h1>{{ title }}</h1><p>{{ name }}</p>""")
+
+
+def inside(address: str) -> str:
+    """The address, when it is a path of this site. Anything else becomes the first page of a reader."""
+    return address if OUR_PATH.fullmatch(address) else HOME
 
 
@@ -41,5 +49,5 @@
     def login_page(next: str = HOME, session: Annotated[str, Cookie()] = "") -> Response:
         if session in sessions:
-            return RedirectResponse(next, 303)
+            return RedirectResponse(inside(next), 303)
         return HTMLResponse(LOGIN.render(next=next))
 
@@ -50,5 +58,5 @@
         session = secrets.token_urlsafe(32)
         sessions[session] = card
-        answer = RedirectResponse(next, 303)
+        answer = RedirectResponse(inside(next), 303)
         answer.set_cookie("session", session, httponly=True, samesite="lax")
         return answer
```

This is an open redirect. The link begins with the real address of the library, so a careful reader trusts it, and the site itself then delivers the reader to someone else. You notice it by looking for every answer with a `Location` that comes from a request.

Asking only for a slash at the start fails, because `//other-site.example` is the address of another host. Searching for `://` fails in both directions: it lets that one pass and refuses a good page that has an address in its query. The answer describes the accepted form instead: one slash, then no second slash, backslash or space. The same function serves the two places.

The checker reads the header as a browser does, but it is not a browser. It also does not know if a path of the library sends the reader outside by itself.

## 3. The Diary That Knows Passwords

[`app/diary.py`](../../practice/m11/the-diary-that-knows-passwords/answer/app/diary.py)

```diff
@@ -1,3 +1,3 @@
-"""The diary of the requests: one line of JSON for each one. This file has defects on purpose."""
+"""The diary of the requests: one line of JSON for each one. It chooses facts, and never copies what a visitor sent."""
 import json
 from pathlib import Path
@@ -9,11 +9,12 @@
     line = {
         "method": request.method,
-        "url": str(request.url),
+        # The address as the code has it, "/invitations/{code}": the real one has the code, and maybe a query.
+        "route": getattr(request.scope.get("route"), "path", None),
         "status": status,
         "person": person,
-        "headers": dict(request.headers),
-        "body": body.decode("utf-8", "replace"),
-        "problems": getattr(request.state, "problems", []),
+        "size": len(body),
+        # Only the place of each problem. The error of Pydantic also has the value that was refused.
+        "problems": [".".join(map(str, problem["loc"])) for problem in getattr(request.state, "problems", [])],
     }
     with (folder / "requests.jsonl").open("a", encoding="utf-8") as file:
-        file.write(json.dumps(line, default=str) + "\n")
+        file.write(json.dumps(line) + "\n")
```

The diary copied what arrived, so it had everything that a visitor sends in secret. Four places had one: the body, the header with the token, the address with the code of an invitation, and the error of the form, because Pydantic keeps the refused value beside the reason. A list of names to hide would miss the last two, and also the next field.

The answer turns the question around. It chooses a few facts that help the support and builds the line with them. The route is as useful as the address, and has no code.

You notice this flaw by making one request of each kind and searching the file for what you typed. The checker does the same with this file only. It does not see the log of the web server, which usually writes the whole address, or the lines of the past nights: those need to be deleted, and the tokens in them ended.

## 4. The Sheet That Calculates

[`app/sheet.py`](../../practice/m11/the-sheet-that-calculates/answer/app/sheet.py)

```diff
@@ -1,8 +1,20 @@
-"""Writes a CSV file that people open in a spreadsheet. This file has defects on purpose."""
+"""Writes a CSV file that people open in a spreadsheet."""
+import csv
+import io
+
+# A spreadsheet reads a cell that begins with one of these as a formula.
+FORMULA = ("=", "+", "-", "@", "\t", "\r", "\n")
+
+
+def as_text(cell: str | int) -> str | int:
+    """A text never becomes a formula. A number was written by our own code, so "-2" stays a number."""
+    return "'" + cell if isinstance(cell, str) and cell.startswith(FORMULA) else cell
 
 
 def make_sheet(columns: list[str], rows: list[list[str | int]]) -> str:
-    lines = [",".join(columns)]
-    for row in rows:
-        lines.append(",".join(str(cell) for cell in row))
-    return "\r\n".join(lines) + "\r\n"
+    file = io.StringIO(newline="")
+    # The module puts quotes around commas, quotes and line breaks, so a text cannot begin another cell.
+    writer = csv.writer(file)
+    writer.writerow(columns)
+    writer.writerows([as_text(cell) for cell in row] for row in rows)
+    return file.getvalue()
```

A CSV file looks like data, but the spreadsheet is an interpreter, and a cell that begins with an equals sign is a command. A formula can do more than an addition: it can read other cells and put them in a link. The file also joined the cells by hand, so a comma in a note was enough to begin a new cell, and the check of the first character alone would not help.

The module `csv` solves the limits of the cells, and one function solves the beginning of the text. Both work when the file is written, because only the file is read by a spreadsheet.

The checker does not open a spreadsheet. [OWASP](https://community.owasp.org/attacks/CSV_Injection) warns that no form is safe in every program: the apostrophe may disappear when the file is saved again, some languages use a semicolon between the cells, and some accept wide versions of the same signs.

## 5. One Coupon, Two Orders

[`app/main.py`](../../practice/m11/one-coupon-two-orders/answer/app/main.py)

```diff
@@ -1,3 +1,3 @@
-"""The orders of a tea shop, with coupons. This service has a defect on purpose."""
+"""The orders of a tea shop, with coupons."""
 import sqlite3
 from collections.abc import Callable, Iterator
@@ -56,5 +56,8 @@
         with database(folder) as db:
             if new.coupon is not None:
-                db.execute("UPDATE coupons SET used = 1 WHERE code = ?", (new.coupon,))
+                # The check above is only a quick answer. This line decides, because the database does it in one step.
+                taken = db.execute("UPDATE coupons SET used = 1 WHERE code = ? AND used = 0", (new.coupon,))
+                if taken.rowcount != 1:
+                    raise HTTPException(409, "This coupon is not valid")
             number = db.execute("INSERT INTO orders (person, coupon, total) VALUES (?, ?, ?)",
                                 (new.person, new.coupon, total)).lastrowid
```

The service read "not used", waited two seconds and then wrote "used". In that time, the fact that it had read stopped being true. The wait makes the problem easy to see, but it exists without it too. You notice it by looking for a decision and a change in two steps.

The answer decides inside the change: the `UPDATE` only touches a coupon that is not used, and `rowcount` says who arrived first. The order is saved in the same transaction, so a refusal saves nothing. The first check stays only as a quick answer.

Two other fixes look right. Marking the coupon before the wait loses it when the partner is down. A lock around everything makes the whole shop wait for one customer. The checker orders two requests at the exact bad moment, and does not prove what happens with many processes under a real load.

## 6. Half a Login

[`app/main.py`](../../practice/m11/half-a-login/answer/app/main.py)

```diff
@@ -1,3 +1,3 @@
-"""The accounts of a savings bank, with a login in two steps. This service has defects on purpose."""
+"""The accounts of a savings bank, with a login in two steps."""
 import hashlib
 import secrets
@@ -27,5 +27,4 @@
 
 class Code(BaseModel):
-    person: str
     code: str
 
@@ -41,15 +40,26 @@
 def create_app(send: Callable[[str, str], None] = print_code) -> FastAPI:
     app = FastAPI()
-    sessions: dict[str, dict[str, str | int | bool]] = {}
-    codes: dict[str, str] = {}
+    # Two places for two different things. A half login is not a session, so no function can take it for one.
+    sessions: dict[str, str] = {}
+    waiting: dict[str, dict[str, str]] = {}
+    tries: dict[str, int] = {}
     emails = {person: person + "@bank.example" for person in PASSWORDS}
 
-    def session_of(authorization: Annotated[str, Header()] = "") -> dict[str, str | int | bool]:
-        session = sessions.get(authorization.removeprefix("Bearer "))
-        if session is None:
+    def token_of(authorization: Annotated[str, Header()] = "") -> str:
+        return authorization.removeprefix("Bearer ")
+
+    Token = Annotated[str, Depends(token_of)]
+
+    def person_of(token: Token) -> str:
+        if token not in sessions:
             raise HTTPException(401, "Log in first")
-        return session
+        return sessions[token]
 
-    Session = Annotated[dict[str, str | int | bool], Depends(session_of)]
+    Person = Annotated[str, Depends(person_of)]
+
+    def start_session(person: str) -> dict[str, str]:
+        token = secrets.token_urlsafe(32)
+        sessions[token] = person
+        return {"token": token, "next": "done"}
 
     @app.post("/login")
@@ -57,38 +67,36 @@
         if not secrets.compare_digest(PASSWORDS.get(form.person, b""), scramble(form.password)):
             raise HTTPException(401, "Wrong name or password")
-        token = secrets.token_urlsafe(32)
-        complete = form.person not in TWO_STEPS
-        sessions[token] = {"person": form.person, "complete": complete, "tries": 0}
-        if not complete:
-            codes[form.person] = f"{secrets.randbelow(10 ** 6):06}"
-            send(form.person, codes[form.person])
-        return {"token": token, "next": "done" if complete else "code"}
+        if form.person not in TWO_STEPS:
+            return start_session(form.person)
+        token, code = secrets.token_urlsafe(32), f"{secrets.randbelow(10 ** 6):06}"
+        waiting[token], tries[token] = {"person": form.person, "code": code}, 0
+        send(form.person, code)
+        return {"token": token, "next": "code"}
 
     @app.post("/login/code")
-    def second_step(form: Code, session: Session, authorization: Annotated[str, Header()] = "") -> dict[str, str]:
-        token = authorization.removeprefix("Bearer ")
-        session["tries"] = int(session["tries"]) + 1
-        if not secrets.compare_digest(codes.get(form.person, "").encode(), form.code.encode()) or not form.code:
-            if session["tries"] == TRIES:
-                del sessions[token]
+    def second_step(form: Code, token: Token) -> dict[str, str]:
+        if token not in waiting:
+            raise HTTPException(401, "Log in first")
+        # The person and the code come from the first step, and never from this request.
+        half = waiting[token]
+        tries[token] += 1
+        right = secrets.compare_digest(half["code"].encode(), form.code.encode())
+        if right or tries[token] == TRIES:
+            del waiting[token], tries[token]
+        if not right:
             raise HTTPException(401, "Wrong code")
-        del codes[form.person]
-        session["complete"] = True
-        return {"token": token, "next": "done"}
+        return start_session(half["person"])
 
     @app.get("/account")
-    def account(session: Session) -> dict[str, str | int]:
-        if not session["complete"]:
-            raise HTTPException(401, "Type the code first")
-        person = str(session["person"])
+    def account(person: Person) -> dict[str, str | int]:
         return {"person": person, "email": emails[person], "balance": 125000}
 
     @app.get("/movements")
-    def movements(session: Session) -> list[dict[str, str | int]]:
-        return [{"person": str(session["person"]), "text": "Salary", "amount": 210000}]
+    def movements(person: Person) -> list[dict[str, str | int]]:
+        return [{"person": person, "text": "Salary", "amount": 210000}]
 
     @app.post("/email")
-    def change_email(form: Email, session: Session) -> dict[str, str]:
-        emails[str(session["person"])] = form.email
+    def change_email(form: Email, person: Person) -> dict[str, str]:
+        emails[person] = form.email
         return {"email": form.email}
 
```

The first step created a session with a mark, "not complete", and each function had to remember to look at it. One of three did. The second step also read the name from the request, so someone with the password of one person could finish the login with the code of another account.

Adding the missing checks passes most of the tests, and the next function will forget again. The answer removes the half session: a login that waits for a code lives in another place, and the function that finds the person cannot see it. The name and the code come from there, and the new token appears only at the end.

You notice this flaw by using the token of the first step in every address, not only in the first page. The checker does not measure time: here a login waits forever for its code, and a real service gives it a few minutes and also counts the wrong passwords.

## 7. An Address Anyone Can Write

[`app/address.py`](../../practice/m11/an-address-anyone-can-write/answer/app/address.py)

```diff
@@ -1,8 +1,17 @@
-"""Finds the address of the visitor. This file has a defect on purpose."""
+"""Finds the address of the visitor."""
+from ipaddress import ip_address
 
 
 def visitor(peer: str, forwarded: list[str], proxies: frozenset[str]) -> str:
     """`peer` opened the connection. `forwarded` has the lines of the header X-Forwarded-For. `proxies` are our own machines."""
-    if forwarded:
-        return forwarded[0].split(",")[0].strip()
+    if peer not in proxies:
+        return peer  # Nobody that we know wrote the header.
+    # Each proxy adds at the end the address that it saw. From the right, the first one that is not ours is the visitor.
+    for text in reversed(",".join(forwarded).split(",")):
+        try:
+            address = str(ip_address(text.strip()))
+        except ValueError:
+            return peer
+        if address not in proxies:
+            return address
     return peer
```

The service believed the first address of the header, which is the part that the visitor writes. Each request had a new one, and so a new limit. The code worked in every honest case, because an honest visitor sends no header, and then the first address is also the last.

The answer asks who wrote each part. The connection cannot be written by hand, and each proxy of ours adds one address at the end. So the reading goes from the right, and stops at the first one that is not ours. [MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Forwarded-For) describes this and the choice of counting the proxies.

The checker does not see production. If someone can reach the service without passing by a proxy, or if the list in the setting is old, the result is wrong again. And an address is not a person: a school may share one, and an attacker may have many.

## 8. The Report of Someone Else

[`app/main.py`](../../practice/m11/the-report-of-someone-else/answer/app/main.py)

```diff
@@ -1,3 +1,3 @@
-"""The reports and the calendar of a music school. This service has defects on purpose."""
+"""The reports and the calendar of a music school."""
 import secrets
 import time
@@ -5,5 +5,5 @@
 from typing import Annotated
 
-from fastapi import FastAPI, Header, HTTPException, Request
+from fastapi import FastAPI, Header, HTTPException
 from fastapi.responses import JSONResponse, Response
 from pydantic import BaseModel, Field
@@ -40,31 +40,27 @@
         return person
 
-    @app.middleware("http")
-    async def fast_pages(request: Request, call_next) -> Response:
-        """The same page is not calculated twice."""
-        if request.method != "GET":
-            return await call_next(request)
-        kept = cache.get(request.url.path)
-        if kept is None:
-            answer = await call_next(request)
-            body = b"".join([part async for part in answer.body_iterator])
-            if answer.status_code != 200:
-                return Response(body, answer.status_code, media_type="application/json")
-            cache.put(request.url.path, body)
-            kept = body
-        return Response(kept, media_type="application/json", headers={"Cache-Control": "public, max-age=60"})
-
+    # The cache is used inside each function, after the login, by who knows what the answer depends on.
     @app.get("/calendar")
-    def calendar(month: Annotated[int, Field(ge=1, le=12)] = 1) -> dict[str, int | str]:
-        calculating("calendar")
-        return {"month": month, "concert": f"Day {month + 10}"}
+    def calendar(answer: Response, month: Annotated[int, Field(ge=1, le=12)] = 1) -> dict[str, int | str]:
+        key = ("calendar", month)
+        if cache.get(key) is None:
+            calculating("calendar")
+            cache.put(key, {"month": month, "concert": f"Day {month + 10}"})
+        answer.headers["Cache-Control"] = "public, max-age=60"
+        return cache.get(key)
 
     @app.get("/reports/{term}")
-    def report(term: Annotated[int, Field(ge=1, le=3)], authorization: Annotated[str, Header()] = "") -> dict[str, str | int | list[int]]:
+    def report(answer: Response, term: Annotated[int, Field(ge=1, le=3)],
+               authorization: Annotated[str, Header()] = "") -> dict[str, str | int | list[int]]:
         person = person_of(authorization)
         if person not in STUDENTS:
             raise HTTPException(404, "Only students have a report")
-        calculating("report")
-        return {"student": person, "term": term, "marks": marks[person, term]}
+        key = ("report", person, term)
+        if cache.get(key) is None:
+            calculating("report")
+            cache.put(key, {"student": person, "term": term, "marks": list(marks[person, term])})
+        # No browser and no machine on the way keeps a copy.
+        answer.headers["Cache-Control"] = "no-store"
+        return cache.get(key)
 
     @app.post("/marks", status_code=201)
@@ -75,5 +71,5 @@
             raise HTTPException(422, "Unknown student")
         marks[new.student, new.term].append(new.mark)
-        cache.remove(f"/reports/{new.term}")
+        cache.remove(("report", new.student, new.term))
         return JSONResponse({"student": new.student}, 201)
 
```

The cache answered before the login was checked, and its key was only the path. Two different questions, "the report of Lucia" and "the report of Pavel", had the same name. The header made it worse: `public` allowed a machine between the school and the students to keep a private page. The query was also missing, so February showed January.

The key must have everything that changes the answer, and the check of who asks must come before the cache. The answer moves the cache inside each function, because only the function knows what its result depends on. Turning the cache off closes the flaw and brings back the two seconds.

You notice this by asking for the same page as two people, one after the other, and then without a login. The checker does not see a cache outside the service, or what is left in the browsers that already received the wrong page.

## 9. One Signature, Two Meanings

[`app/signing.py`](../../practice/m11/one-signature-two-meanings/answer/app/signing.py)

```diff
@@ -1,9 +1,12 @@
-"""Signs the values of a link. This file has defects on purpose."""
+"""Signs the values of a link."""
 import hashlib
 import hmac
+import json
 
 
 def sign(key: bytes, kind: str, values: list[str | int]) -> str:
-    text = "".join(str(value) for value in values)
+    # JSON marks where each value begins and ends, and writes a quote inside a value in another way.
+    # So two different lists never give the same text. The kind is signed too: a gift is not an invitation.
+    text = json.dumps([kind, *values])
     return hmac.new(key, text.encode(), hashlib.sha256).hexdigest()
 
```

An HMAC protects a row of bytes, and nothing else. The service joined the fields without a limit, so `For seat 9` with 50 and `For seat ` with 950 gave the same bytes, and the same correct signature. The kind was left out too, so one signature had two readings.

A separator only moves the problem, because the visitor can type the separator. Quotes written by hand fail in the same way. The text needs a form in which two different lists never look equal. JSON has it, since it changes the quotes that are inside a value. The length before each value also works. Then the kind enters as the first value.

You notice this by asking which other values would give the same signed text. The checker tries many marks, and not all of them. It also does not ask for what these links still lack: a date of expiry and one use only.

## 10. The Export of Yesterday

[`app/main.py`](../../practice/m11/the-export-of-yesterday/answer/app/main.py)

```diff
@@ -1,3 +1,3 @@
-"""The projects of a construction company, with exports that are prepared later. This service has defects on purpose."""
+"""The projects of a construction company, with exports that are prepared later."""
 import csv
 import io
@@ -67,7 +67,7 @@
     @app.post("/projects/{project}/exports", status_code=202)
     def ask(project: str, person: Person) -> dict[str, str]:
-        role = role_in(project, person)
+        role_in(project, person)
         number = secrets.token_urlsafe(16)
-        exports[number] = {"project": project, "person": person, "costs": role == "manager", "status": "waiting", "file": ""}
+        exports[number] = {"project": project, "person": person, "costs": False, "status": "waiting", "file": ""}
         return {"id": number}
 
@@ -77,4 +77,10 @@
         for export in list(exports.values()):
             if export["status"] == "waiting":
+                # Time has passed since the request, so the role is the one of this moment.
+                role = members[export["project"]].get(export["person"])
+                if role is None:
+                    export["status"] = "refused"
+                    continue
+                export["costs"] = role == "manager"
                 file = io.StringIO(newline="")
                 writer = csv.writer(file)
@@ -86,17 +92,25 @@
     app.state.prepare = prepare
 
+    def export_of(number: str, person: str) -> dict[str, Any]:
+        """The export, for the person who asked for it and who may still see all that it has."""
+        export = exports.get(number)
+        if export is None or export["person"] != person:
+            raise HTTPException(404, "Unknown export")
+        role = members[export["project"]].get(person)
+        if role is None or export["costs"] and role != "manager":
+            raise HTTPException(404, "Unknown export")
+        return export
+
     @app.get("/exports/{number}")
     def status(number: str, person: Person) -> dict[str, str]:
-        if number not in exports:
-            raise HTTPException(404, "Unknown export")
-        return {"project": exports[number]["project"], "status": exports[number]["status"]}
+        export = export_of(number, person)
+        return {"project": export["project"], "status": export["status"]}
 
     @app.get("/exports/{number}/file")
     def deliver(number: str, person: Person) -> Response:
-        if number not in exports:
-            raise HTTPException(404, "Unknown export")
-        if exports[number]["status"] != "ready":
+        export = export_of(number, person)
+        if export["status"] != "ready":
             raise HTTPException(409, "Not ready")
-        return Response(exports[number]["file"], media_type="text/csv", headers={"Content-Disposition": 'attachment; filename="tasks.csv"'})
+        return Response(export["file"], media_type="text/csv", headers={"Content-Disposition": 'attachment; filename="tasks.csv"'})
 
     return app
```

The permission was checked at the counter and never again. The work had three moments, the request, the preparation and the delivery, and the service treated the answer of the first one as a fact that lasts. Between them, a person may leave or change role. The long number of the export looked like a protection, and it only says that nobody guesses it: a link in an old email still has it.

The answer asks again at each moment. The preparation uses the role of now, and writes down if the file has costs. The delivery compares that fact with the role of now, through one function that serves both addresses.

You notice this by drawing the time between the check and the use. The checker cannot see the files that were already downloaded. It also does not ask how long a file lives: deleting it after one day makes this whole question smaller.

## 11. Tests That Notice Nothing

[`tests/test_access.py`](../../practice/m11/tests-that-notice-nothing/answer/tests/test_access.py)

```diff
@@ -1,27 +1,47 @@
-"""Who may see and change the records of the clinic. All these tests pass, and they notice almost nothing, on purpose."""
+"""Who may see and change the records of the clinic."""
 import pytest
 
-
-def test_a_visitor_without_a_login_sees_nothing(ask):
-    assert ask(None, "GET", "/animal/1").status_code != 200
+STAFF = ["vera", "remo", "inga"]
 
 
-def test_a_client_does_not_see_the_animal_of_another(ask):
+def treatments(ask, number):
+    """What the clinic has now, read by someone who always may."""
+    return ask("vera", "GET", f"/animals/{number}").json()["treatments"]
+
+
+@pytest.mark.parametrize("person", [None, "nobody"])
+@pytest.mark.parametrize("method, path, values", [("GET", "/animals", {}), ("GET", "/animals/1", {}),
+                                                  ("POST", "/animals/1/treatments", {"text": "Bath"})])
+def test_a_visitor_without_a_login_sees_nothing(ask, person, method, path, values):
+    assert ask(person, method, path, **values).status_code == 401
+
+
+def test_a_client_sees_their_animal_and_not_the_one_of_another(ask):
+    assert ask("carl", "GET", "/animals/1").json()["name"] == "Pipa"
     answer = ask("carl", "GET", "/animals/2")
-    if answer.status_code == 404:
-        assert "Bolt" not in answer.text
+    assert answer.status_code == 404
+    assert "Bolt" not in answer.text
 
 
 def test_the_list_of_a_client_has_only_their_animals(ask):
-    names = [animal["name"] for animal in ask("carl", "GET", "/animals").json()]
-    assert "Pipa" in names
+    assert [animal["name"] for animal in ask("carl", "GET", "/animals").json()] == ["Pipa"]
+    assert [animal["name"] for animal in ask("dora", "GET", "/animals").json()] == ["Bolt"]
 
 
-@pytest.mark.parametrize("person", ["remo", "carl"])
-def test_only_a_vet_writes_treatments(ask, person):
-    answer = ask(person, "POST", "/animals/1/treatments", note="Ready to go home")
-    assert answer.status_code >= 400
+@pytest.mark.parametrize("person", STAFF)
+def test_who_works_in_the_clinic_sees_every_animal(ask, person):
+    assert [animal["name"] for animal in ask(person, "GET", "/animals").json()] == ["Pipa", "Bolt"]
+    assert ask(person, "GET", "/animals/2").status_code == 200
+
+
+# Every role except the vet, and not only the first one that we remember. The status and the effect are both checked.
+@pytest.mark.parametrize("person, number, status", [("remo", 1, 403), ("inga", 1, 403), ("carl", 1, 403), ("carl", 2, 404)])
+def test_only_a_vet_writes_treatments(ask, person, number, status):
+    before = treatments(ask, number)
+    assert ask(person, "POST", f"/animals/{number}/treatments", text="Ready to go home").status_code == status
+    assert treatments(ask, number) == before
 
 
 def test_the_vet_writes_a_treatment(ask):
-    assert ask("vera", "POST", "/animals/1/treatments", text="Bath")
+    assert ask("vera", "POST", "/animals/1/treatments", text="Bath").status_code == 201
+    assert treatments(ask, 1) == ["Vaccine", "Bath"]
```

Each old test had a good name and a way to pass without proving it. One used `/animal/1`, an address that does not exist, and accepted anything except 200. One had its check inside an `if`. One asked if the right animal was in the list, and not if the wrong one was out. One sent the field `note`, so the refusal was about the form and not about the role. The last one never looked at the answer.

The repair says the exact status, looks at the effect as another person, and tries every role, because a rule such as "not the reception" lets the intern enter. It also proves that the vet can still write.

The way to trust a test is to break the code and see it fail. The checker does this with six mistakes only. A tool of mutation testing does it with many more, and still does not know a rule that nobody wrote down.

## 12. Many Doors, One Key

[`rule.py`](../../practice/m11/many-doors-one-key/answer/rule.py)

```diff
@@ -1,3 +1,3 @@
-"""Finds one password tried against many names, in the log of a login. This file has parts missing on purpose.
+"""Finds one password tried against many names, in the log of a login.
 
     python rule.py office.jsonl attack.jsonl
@@ -8,4 +8,5 @@
 import sys
 from collections import defaultdict
+from datetime import datetime
 from pathlib import Path
 
@@ -15,12 +16,44 @@
 
 
+def moment(event: dict) -> float:
+    return datetime.fromisoformat(event["at"]).timestamp()
+
+
+def without_success(events: list[dict]) -> list[dict]:
+    """The refusals of people who did not enter from this address soon after. The others were typing mistakes."""
+    entered = defaultdict(list)
+    for event in events:
+        if event["event"] == "accepted":
+            entered[event["who"]].append(moment(event))
+    return [event for event in events if event["event"] == "refused"
+            and not any(0 <= time - moment(event) <= MISTAKE for time in entered[event["who"]])]
+
+
+def busiest(refusals: list[dict]) -> tuple[set[str | None], float]:
+    """The largest group of names in any window of 30 minutes, and when that window begins."""
+    best: tuple[set[str | None], float] = (set(), 0)
+    for first in refusals:
+        start = moment(first)
+        names = {event["who"] for event in refusals if 0 <= moment(event) - start <= WINDOW}
+        if len(names) > len(best[0]):
+            best = names, start
+    return best
+
+
 def find(events: list[dict]) -> list[dict]:
     """One alert for each address: {"address": ..., "names": [...], "entered": [...]}."""
-    refused = defaultdict(set)
-    for event in events:
-        if event["event"] == "refused":
-            refused[event["from"]].add(str(event["who"]))
-    return [{"address": address, "names": sorted(names), "entered": []}
-            for address, names in sorted(refused.items()) if len(names) >= NAMES]
+    by_address = defaultdict(list)
+    for event in sorted(events, key=moment):
+        by_address[event["from"]].append(event)
+    alerts = []
+    for address, group in sorted(by_address.items()):
+        names, start = busiest(without_success(group))
+        if len(names) < NAMES:
+            continue
+        accepted = [event for event in group if event["event"] == "accepted"]
+        before = {event["who"] for event in accepted if moment(event) < start}
+        entered = {event["who"] for event in accepted if moment(event) >= start} - before
+        alerts.append({"address": address, "names": sorted(name for name in names if name is not None), "entered": sorted(entered)})
+    return alerts
 
 
```

The old rule counted names that were refused, and a busy office has many. What separates the two stories is the end: an honest person types again and enters, and the attacker goes to the next name. So the rule removes the refusals with a happy end, and only then counts.

The time also matters. Fixed half hours cut a slow attack in two, and a rule without time adds the mistakes of a whole week. `entered` is the most useful part of the alert, because it says which account to look at first.

You judge a rule like this with two files, one that must ring and one that must not. The checker does not see an attack that uses many addresses, or one that is slower than your period. Both need another story, such as the refusals of the whole service compared with a normal day. The answer also compares all the refusals of an address with each other, which is slow for a very large log.

---

[Guide](../../README.md) · [Back to the statements](../../challenges/README.md)

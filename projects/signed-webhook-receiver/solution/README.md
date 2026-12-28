# Signed Webhook Receiver: solution

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Files

[`app/main.py`](../../../practice/m09/signed-webhook-receiver/answer/app/main.py)

```diff
@@ -1,3 +1,3 @@
-"""The payments of the theater. This file has defects on purpose."""
+"""The payments of the theater."""
 import time
 from collections.abc import Callable
@@ -12,4 +12,7 @@
 def create_app(folder: Path, keys: list[str], clock: Callable[[], float] = time.time, wait: float = 5) -> FastAPI:
     """`wait` is how many seconds a request waits for a database that is busy."""
+    # Without a good key, nobody could tell a true notice from a false one. It is better not to start.
+    if not 1 <= len(keys) <= 2 or min(map(len, keys)) < 32:
+        raise ValueError("One or two keys are necessary, each with 32 characters or more")
     database.prepare(folder, wait)
     app = FastAPI()
```

[`app/notices.py`](../../../practice/m09/signed-webhook-receiver/answer/app/notices.py)

```diff
@@ -1,38 +1,66 @@
-"""The notices of the payment company. This file has defects on purpose."""
+"""The notices of the payment company: signed, recent and new.
+
+The answer is an instruction for the sender. 200: it is done, or it was already done. 4xx: do not repeat it, a
+person has to look. 5xx: repeat it later, because then it can work.
+"""
 import hashlib
 import hmac
-import json
-from typing import Literal
+import logging
+from typing import Annotated, Literal
 
-from fastapi import APIRouter, HTTPException, Request
-from pydantic import BaseModel
+from fastapi import APIRouter, Depends, HTTPException, Request
+from pydantic import BaseModel, Field, ValidationError
 
 from app.database import Database
 
 router = APIRouter()
+TOLERANCE = 5 * 60
+log = logging.getLogger("theater.notices")
 
 
 class Notice(BaseModel):
-    id: str
-    payment: str
-    sequence: int
+    id: str = Field(min_length=1, max_length=100)
+    payment: str = Field(min_length=1, max_length=100)
+    sequence: int = Field(ge=1)
     status: Literal["partial", "paid", "refunded"]
     amount: int
 
 
+def sign(key: str, moment: str, body: bytes) -> str:
+    return hmac.new(key.encode(), moment.encode() + b"." + body, hashlib.sha256).hexdigest()
+
+
+async def signed_notice(request: Request) -> Notice:
+    """Check the exact bytes that arrived, and only then read them."""
+    body = await request.body()
+    moment, signature = request.headers.get("notice-time", ""), request.headers.get("notice-signature", "")
+    good = [hmac.compare_digest(sign(key, moment, body).encode(), signature.encode()) for key in request.app.state.keys]
+    if not any(good):
+        raise HTTPException(401, "Wrong signature")
+    if not moment.isdecimal() or len(moment) > 12 or abs(request.app.state.clock() - int(moment)) > TOLERANCE:
+        raise HTTPException(401, "Old or incomplete notice")
+    # During a change of the key, this says who still uses the old one. The key itself never goes to the log.
+    log.warning("notice signed with key %d of %d", good.index(True) + 1, len(good))
+    try:
+        return Notice.model_validate_json(body)
+    except ValidationError:
+        # The company really wrote this. The same text would fail again tomorrow, so a person has to look.
+        raise HTTPException(422, "This notice does not have the agreed form") from None
+
+
 @router.post("/notices")
-def receive(request: Request, db: Database, notice: Notice) -> dict[str, str]:
-    signature = request.headers.get("notice-signature")
-    if signature:
-        body = json.dumps(notice.model_dump()).encode()
-        text = request.headers.get("notice-time", "").encode() + b"." + body
-        if signature != hmac.new(request.app.state.keys[0].encode(), text, hashlib.sha256).hexdigest():
-            raise HTTPException(401, "Wrong signature")
-    db.execute("INSERT INTO notices (id, payment, at) VALUES (?, ?, ?)", (notice.id, notice.payment, int(request.app.state.clock())))
-    db.commit()
-    done = db.execute("UPDATE payments SET status = ?, received = received + ?, sequence = ? WHERE id = ?",
-                      (notice.status, notice.amount, notice.sequence, notice.payment))
+def receive(request: Request, db: Database, notice: Annotated[Notice, Depends(signed_notice)]) -> dict[str, str]:
+    # Nothing is saved before the last line. A refusal in the middle also forgets the identifier.
+    new = db.execute("INSERT INTO notices (id, payment, at) VALUES (?, ?, ?) ON CONFLICT DO NOTHING",
+                     (notice.id, notice.payment, int(request.app.state.clock())))
+    if new.rowcount == 0:
+        return {"result": "repeated"}
+    # Money is added in any order. The status is the one of the highest sequence, and not of the last to arrive.
+    done = db.execute("""UPDATE payments SET received = received + :amount,
+                                status = CASE WHEN :sequence > sequence THEN :status ELSE status END,
+                                sequence = MAX(sequence, :sequence) WHERE id = :payment""", notice.model_dump())
     if done.rowcount == 0:
-        raise HTTPException(404, "No such payment")
+        # The notice may be faster than our own box office. A little later, the payment exists.
+        raise HTTPException(503, "This payment is not known yet", {"Retry-After": "60"})
     db.commit()
     return {"result": "done"}
```

[`key-change.md`](../../../practice/m09/signed-webhook-receiver/answer/key-change.md)

```diff
@@ -1,15 +1,30 @@
 # Changing the key of the notices
 
-Who does each step: TODO
+Who does each step: the person on duty at the theater (T) and the contact of the payment company (C). They agree on a day with both at work.
+
+The payment company does not repeat a notice that receives 401. So no notice may ever arrive signed with a key that the theater does not accept yet.
 
 ## Steps
 
-TODO: number them. For each one, say which keys the theater accepts and which key the payment company uses.
+| Step | Who | The theater accepts | The company signs with |
+|---|---|---|---|
+| 1. Create a new key with `python -c "import secrets; print(secrets.token_hex(32))"` and give it by the channel of the contract, never by email or chat | T | old | old |
+| 2. Start every copy of the service with `WEBHOOK_KEYS=old,new` | T | old, new | old |
+| 3. Prove the new key: a signed notice about a payment of test receives 200 | T | old, new | old |
+| 4. Change the key, on any day after step 3 | C | old, new | new |
+| 5. Wait for the end of the notices that were signed before step 4, and start with `WEBHOOK_KEYS=new` | T | new | new |
+| 6. Delete the old key from the place where the keys are kept | T | new | new |
 
 ## How we know that a step is finished
 
-TODO
+- Step 2: every copy of the service was started again, and step 3 was tried in each one.
+- Step 4: the company says so, and the log shows only notices signed with the second key for one day. The log says the position of the key, never the key.
+- Step 5: the company signs again each time that it repeats a notice, so an old signature lives five minutes at most. One day is for the machines of the company that were late.
+- After step 5: the list of failed notices of the company is empty.
 
 ## If something goes wrong
 
-TODO: how to go back at each step, and what to do if a stranger has the old key.
+- Before step 4, go back to `WEBHOOK_KEYS=old`. Nothing was signed with the new key.
+- At step 4, the company goes back to the old key. The theater still accepts both.
+- After step 5, if 401 appears, put `WEBHOOK_KEYS=old,new` back and ask the company to send the failed notices again. The identifiers make the repetition safe.
+- If a stranger has the old key, there is no step 2 with two keys. Remove the old key at once, accept that some notices receive 401, give the new key to the company, and then ask for the failed notices again.
```

## Verification

We ran both versions on Linux. In the start, a notice without any signature works, and a signed one does not:

```text
no signature, paid, 9000      200 {"result":"done"}
python send.py ...            401 {"detail":"Wrong signature"}
```

In the solution, with two keys, on a new payment:

```text
no signature, paid, 9000                  401 {"detail":"Wrong signature"}
sequence 2, paid, 100, old key            200 {"result":"done"}
the same notice again                     200 {"result":"repeated"}
sequence 1, partial, 50, new key          200 {"result":"done"}
--age 4000                                401 {"detail":"Old or incomplete notice"}
a payment that does not exist             503 {"detail":"This payment is not known yet"}

GET /payments/P-1                         {"id":"P-1","status":"paid","received":150}
log                                       notice signed with key 2 of 2
```

The late notice added its 50 cents and did not change `paid`. The checker finds 13 problems in the start, with the document, and none in the solution.

## Decisions

**The bytes, and not the JSON.** The old code read the body, wrote it again and signed the result. Python puts a space after each comma, and the company does not. The data were equal and the signature was not. In the solution, `signed_notice` reads the raw body, and the model of the notice is made only after the check.

**`id` and `sequence` answer different questions.** `id` says "did I already count this?", and protects the sum. `sequence` says "is this newer than what I know?", and protects the status. Rejected: refusing a notice with a lower `sequence`. The status would be right, and the money of the late notice would disappear.

**The status is a message to a machine.** 503 for an unknown payment looks strange, because 404 describes it better. But 404 means "do not come back", and the payment will exist in a second. In the same way, 409 for a repeated notice would fill the list of a person with notices that went well.

**One transaction, and the identifier inside it.** The 503 also forgets the `id`, because nothing was saved. If the identifier were saved first, the second try would be "repeated", and the money would be lost with a 200.

**The change of the key depends on the contract.** The company does not repeat after a 401. So a wrong order of the steps does not cause a delay: it loses notices. That is why step 3 of the document proves the new key before the company uses it.

## What was left out

The body has no limit of size before the signature is calculated. `PUT /payments` has no login, because the exercise is about the notices: in real life only the box office reaches it. The receiver believes the company, so a mistake of the company enters with a good signature. A daily comparison between the two systems finds this, and also a notice that nobody ever sent.

## Extensions

1. When the company cannot send it again. The time of the signature does not help, because each new try has a new one. The contract gives the number: three days of tries, and some margin for a list that a person sends again by hand. We would keep 90 days and delete by the column `at`. The portal of the lessons keeps only minutes, because there the identifier only stops a copy of a signed notice, and repeating a status adds no money.
2. It receives 503 for three days, and then the company gives up. That is acceptable for the company and bad for us, because we never noticed. Save the notice in a table of its own, answer 200, and apply it when the payment appears. After one hour without a payment, a person receives an alert. It is more code, and then the responsibility for not losing it is ours.

---

[Guide](../../../README.md) · [Back to the project](../README.md)

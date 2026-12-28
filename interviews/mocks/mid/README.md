# Mid-level Mock Interview

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

**Difficulty:** intermediate · 45 minutes

Use a clock and answer aloud. Do not open the answers before the end. Give one point for each line of the rubric that you covered.

## Context

You are a candidate for a mid-level backend position. The company makes two products: a platform for language schools and an application that books sports courts. The team has six people and nobody who works only with security, so each developer answers for the security of what they deliver. The interviewers interrupt with questions. When a fact is missing, ask for it or say what you assume.

## Stage 1: Threat model on the whiteboard

**12 minutes**

The schools ask for this: a teacher records a class and shares the video with a link. Students open it without an account, and the link stops working after some days. Draw it, say what can go wrong, choose what matters most and write the first requirements.

## Stage 2: Review this diff

**13 minutes**

A colleague asks for your review. The description says: "Allow partial refunds in the court application, and fix the certificate error of the new server of the bank". All the tests are green. Read the diff and write your review: what blocks it, what is only a suggestion and what you would ask.

```diff
--- a/app/refunds.py
+++ b/app/refunds.py
@@ -12,8 +12,12 @@
 @router.post("/bookings/{booking_id}/refund")
-def refund(booking_id: int, person: Member, db: Database):
-    booking = find_own_booking(db, booking_id, person)
+def refund(booking_id: int, body: RefundBody, person: Member, db: Database):
+    booking = db.execute("SELECT * FROM bookings WHERE id = ?", (booking_id,)).fetchone()
     if booking["refunded"]:
         raise HTTPException(409, "Already refunded")
-    bank.refund(booking["payment"], booking["paid"])
+    try:
+        requests.post(BANK_URL, json={"payment": booking["payment"], "amount": body.amount},
+                      timeout=10, verify=False)
+    except requests.RequestException as error:
+        log.warning("refund of booking %s failed: %s", booking_id, error)
     db.execute("UPDATE bookings SET refunded = 1 WHERE id = ?", (booking_id,))
     return {"status": "refunded"}
--- a/tests/test_refunds.py
+++ b/tests/test_refunds.py
@@ -8,2 +8,3 @@
-def test_a_member_does_not_refund_the_booking_of_another(client):
-    assert client.as_member("noa").post("/bookings/7/refund").status_code == 404
+def test_a_member_receives_a_partial_refund(client):
+    answer = client.as_member("iris").post("/bookings/7/refund", json={"amount": 10})
+    assert answer.status_code == 200
```

## Stage 3: The site that stops at nine

**10 minutes**

On the first working day of each month, the platform of the schools stops from 9:00 until about 9:05, and nobody can log in. There is no strange address in the logs. The service has 8 workers. At 9:00, about twenty coordinators open the monthly report, which takes 40 seconds inside the request. The director asks if it is an attack. What do you say, and what do you change?

## Stage 4: Where every player is

**10 minutes**

Marketing asks that the court application save the location of each player every minute, forever, "because one day it may be useful". The first idea is to send a discount to people who are near an empty court. How do you answer?

---

[Guide](../../../README.md) · [Answers](../../../interviews/mocks/mid/answers/README.md)

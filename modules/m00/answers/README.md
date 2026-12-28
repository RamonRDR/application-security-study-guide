# M00: Answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## What Application Security Is

1. Threat. It exists even if the system has no flaw. A flaw would be, for example, an account that still works after the person left.
2. Flaw. The system allows something that it should limit.
3. Risk. The sentence has the chance and the damage.
4. The mixed one. The flaw is the page that shows the query. The threat is the visitor who prepares an attack with it.

Your own three are good when the flaw names something that you could change, the threat names someone and an action, and the risk says both how likely and how bad. "Hackers could invade it" has no flaw and no damage, so nobody can act on it.

[Back to the lesson](../what-is-application-security/README.md)

## Permission and Limits

1. Not yet. Your friend owns the content and not the service that runs it, and a sentence in a conversation has no limits. The company that rents the store must allow it too, often in a public page of rules.
2. No. `mail.example` is not on the list, so it is outside, even with the same owner. You may tell the company that the address exists, or ask for a wider permission.
3. Stop there. The flaw is proved, and the loop only copies data. Write the report with one example, hide what identifies people, and say that you did not go further. On Saturday, even the first test is outside.
4. Yes. The machine and the copy are yours, the license of the guide allows it, and the portal answers only to your machine.

A good permission for your friend names the people and the systems. For example:

- **Who:** Bruno, owner of the store, together with the rules for tests of the service that he rents.
- **What:** only the test store, with two accounts created for this.
- **How:** by hand, without many requests at the same time and without messages to customers.
- **When:** from Monday to Friday of next week.
- **Whom to tell:** Bruno, by the phone that he gave, on the same day.

[Back to the lesson](../permission-and-limits/README.md)

## The Stockgate Portal

1. M03 teaches five. Stage 0.6 fixes the most, six, because it joins two modules: M06 with two and M07 with four.
2. In `app/orders.py`, function `change_price`. It does not check the status of the order, so a price that was already approved can still change.
3. `script-in-a-comment`, in `app/templates/order.html`. The function that saves the comment stores a text, which is correct. The mistake happens when the page shows this text as if it were part of the HTML.
4. A03, Software Supply Chain Failures: problems that come with the packages and tools of other people. To plant it, we would need to install a package with a known flaw on your machine. The guide never does that. M08 teaches the subject with tools that check the list of packages.

[Back to the lesson](../the-stockgate-portal/README.md)

## Preparing the Environment

1. The new phone is still there, because it is in the file `data/stockgate.db`. You are also still logged in: the session is a row in the same file, and your browser kept the cookie with its number.
2. The portal creates the file again with the original data. The phone is the old one, and you have to log in, because the row of your session is gone. This is the fastest way to undo an experiment.
3. It checks that the address of the visitor belongs to the same machine, and that the name in the request is `127.0.0.1` or `localhost`. The second check stops a page of another site that gives its own name to your machine. In both cases the answer is 403, with this text:

```text
This practice portal answers only to its own machine
```

[Back to the lesson](../preparing-the-environment/README.md)

## Following a Request

1. The page sends `phone` and `greeting`. The function also accepts `company` and `role`, which no form of the portal shows.
2. The table:

| Data | What the code believes | Where it is checked |
|---|---|---|
| Session cookie | It says who the person is | `current_person`, with numbers that are easy to guess |
| `phone` | It is a phone | Nowhere, but the page shows it as text, so the damage is small |
| `greeting` | It is a sentence | Nowhere. `profile` runs it as a template |
| `company` and `role` | Nobody will send them | Nowhere. A supplier who sends `role=staff` becomes staff |

3. No. The line `for column in ("company", "role", "phone", "greeting"):` has a fixed list, and the visitor only decides which of these four names are in the form. The f-string is not an injection here. The mistake is in the list, which has two names too many. An alarm about the f-string would point to the right line for the wrong reason.

[Back to the lesson](../following-a-request/README.md)

## Your First Security Test

1. The guide uses 409: the request is well formed and Ana may change prices of her company, but it conflicts with the current state of the order. A 403 is also defensible, if your team uses it for every refusal. What matters is that the test and the portal agree on one.
2. One solution:

```python
def test_an_approved_price_does_not_change(log_in):
    ana = log_in("ana")
    assert ana.post("/orders/1/price", data={"price": "99000"}).status_code == 409
    assert "12000 cents, approved" in ana.get("/orders/1").text
```

3. The portal accepted the change, and the test client followed it to the page of the order:

```text
E       AssertionError: assert 200 == 409
```

The second `assert` matters. A portal that answers 409 after saving the new price would pass a test that checks only the status.

[Back to the lesson](../your-first-security-test/README.md)

## Prove, Fix and Check

1. The order must be open. Everything else is refused:

```python
    order = find_order(db, order_id, person)
    if order["status"] != "open":
        raise HTTPException(409, "The price was already approved")
    db.execute("UPDATE orders SET price = ? WHERE id = ?", (price, order_id))
```

The checker accepts the two flaws together, and the 38 tests pass:

```bash
python ../application-security-study-guide/practice/check.py staff-page-open-to-suppliers price-changed-after-the-approval
```

```text
2 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

2. An order that was `sent` or `delivered`. It passed through the approval too, and its price is as closed as before. The colleague wrote a list of what is forbidden, and the list was not complete. The rule says what is allowed, "only while open", and a status that someone creates next year will be refused without any change.
3. This test fails with the fix of the colleague and passes with yours:

```python
def test_a_sent_order_does_not_change_its_price(visitor, log_in):
    visitor.post("/webhooks/deliveries", json={"order": 1, "status": "sent"})
    ana = log_in("ana")
    assert ana.post("/orders/1/price", data={"price": "99000"}).status_code == 409
    assert "12000 cents, sent" in ana.get("/orders/1").text
```

Did you notice that `visitor` never logged in and still changed the status of an order? That is another planted flaw, `notice-without-a-signature`, and module M07 closes it. M04 comes back to the two flaws of this lesson and asks how to never forget such a check.

[Back to the lesson](../prove-fix-and-check/README.md)

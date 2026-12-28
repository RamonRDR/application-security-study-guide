# M04: Answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## The Order of Someone Else

1. We ran it, and this is what Ana receives, in the order of the test:

```text
page       404
comment    404
price      404
document   404
read       200 practice
tracking   400
```

The dangerous lines are the ones that look right. The comment, the price and the document were saved, and then the portal sent Ana to the page of the order, which answered 404. Bruno finds the text "I was here", a new file and a price of 1 cent. This is why the test looks at the page of Bruno at the end, and not only at the statuses of Ana. The 400 of the tracking is not a defense either: the portal opened the address, and nothing answered there.

2. It stops someone who tries number after number, and it hides how many orders exist. It does not answer the question "may you?". The identifier is in the address, so it appears in the history of a shared computer, in a message with the link, in a log or in a report. A person who left the company also keeps the old links. A good answer accepts the random identifier as one more layer and keeps the comparison.

3. They receive no number. The functions use `person["id"]`, which comes from the session, so there is nothing to change in the address. When a page is always about the person who asks, this is the best design: a question that nobody can forget, because it does not exist.

[Back to the lesson](../the-order-of-someone-else/README.md)

## Functions Hidden by the Menu

1. Before the repair, Carla receives 200 and the price changes. The test:

```python
def test_the_staff_does_not_change_a_price(log_in):
    carla = log_in("carla")
    assert carla.post("/orders/2/price", data={"price": "1"}).status_code == 403
    assert "3500 cents, open" in carla.get("/orders/2").text
```

The first lines of `change_price`:

```python
    if person["role"] != "supplier":
        raise HTTPException(403, "Only the supplier changes the price")
```

One side proposes the price and the other accepts it. If the staff could do both, one person could write any price in the name of a supplier and approve it alone. More power than the work needs is a risk even with honest people, because a stolen session has the same power.

2. (a) 403: she may see the order, and the function is not for her role. (b) 403 too: the role is checked first, and the answer is the same for any number, so it says nothing about order 4. (c) 404: it does not exist. (d) 403: the function is not for suppliers. (e) 404: the document belongs to a record that she may not know about.

3. `/feed/orders` and `/webhooks/deliveries`, which other systems call, `/health`, and `/docs` with its description in `/openapi.json`. The pages do not mention them, so the list must come from the code: search for `@router` and `@app`, or open `/docs`. A good answer looks at the routes and not at the screens. In [Testing Every Role](../testing-every-role/README.md) a test will make this list for you.

[Back to the lesson](../functions-hidden-by-the-menu/README.md)

## Fields Nobody Should Send

1. Four calls need the two fields. In `tests/test_security.py`, they are in `test_the_phone_is_a_phone`, `test_long_texts_are_refused` and `test_the_greeting_does_not_run`:

```python
        assert ana.post("/profile", data={"phone": phone, "greeting": "Hello"}).status_code == 422
```

```python
    assert ana.post("/profile", data={"phone": "555-0101", "greeting": "a" * 201}).status_code == 422
```

```python
    page = log_in("ana").post("/profile", data={"phone": "555-0101", "greeting": "{{ 111 * 111 }} for {{ company }}"}).text
```

The last one is in `tests/test_portal.py`, in `test_the_greeting_cannot_reach_the_machine`. It never looked at the status, so the refused form left the old greeting there, and the test was happy:

```python
    ana.post("/profile", data={"phone": "555-0101", "greeting": "{{ company.__class__.__mro__ }}"})
```

To prove that a test became useless, remove the defense and see if it notices. We took out the check of the phone and the limit of 200 characters. Before this repair, the suite did not lose one more test. After it, `test_the_phone_is_a_phone` and `test_long_texts_are_refused` fail, as they should. Put both defenses back.

2. Refusing tells you early that someone is trying fields, or that a program has a spelling mistake: `prise=100` receives an error, and not a silence. The cost is that a page with one extra field stops working, for example after a new version of the form. For the profile, ignoring is enough, because the list already protects the role. For a program that sends orders, refuse: a wrong name of a field is a mistake that both sides want to know about. Another choice with a reason is also good.

3. An example:

| Column | Who changes it | Where it appears |
|---|---|---|
| `name`, `company`, `role` | Nobody in the portal. Nortefrio decides them outside it | The own profile and the page of the staff |
| `phone` | The person, in the profile | The own profile and the page of the staff |
| `password` | The person, by the reset with a code | Nowhere, not even as a hash |
| `second_factor` | The person, in its own page and with a valid code | Once, to the person, before it is turned on |

A good table has at least one column that nobody may change by a form, and separates "who changes" from "who sees".

[Back to the lesson](../fields-nobody-should-send/README.md)

## Separating Companies

1. The comment reaches its company through its order, so the query joins the two tables and uses the same rule. In the class `Orders`:

```python
    def count_comments(self) -> int:
        query = f"SELECT COUNT(*) FROM comments JOIN orders ON orders.id = comments.order_id WHERE {self.rule}"
        return self.db.execute(query, {"company": self.company}).fetchone()[0]
```

The test:

```python
from app.store import Orders


def test_comments_are_counted_by_company(portal, log_in):
    log_in("bruno").post("/orders/3/comments", data={"text": "On Monday"})
    db = connect(portal.state.folder)
    people = db.execute("SELECT * FROM people ORDER BY name").fetchall()
    found = {person["name"]: Orders(db, person).count_comments() for person in people}
    db.close()
    assert found == {"ana": 0, "bruno": 1, "carla": 1}
```

Without `WHERE {self.rule}`, Ana receives 1: she learns that a competitor is talking with Nortefrio. A number is also data. Delete the method and its test when you finish, because no page uses them.

2. Only the first. The second has small letters, the third gets the name from a variable, and in the fourth the word before `orders` is another one. The test catches the honest mistake of a colleague who writes as the rest of the code does. It does not stop someone who wants to pass. You can improve the expression, and you cannot make it complete, so the review of the code is still needed.

3. Nothing: the role is not `staff`, so the rule is `company = 'Nortefrio'`, and no order has it. The person will complain, and nobody will have seen too much. That is a good default. The change goes in `Orders.__init__`, the only place that turns a person into a rule, with a table that says which companies each auditor may read. A good answer:

- Does not give the auditor the role `staff` "for now", because the staff also approves.
- Keeps the companies in the data, and not in a list of names in the code.
- Notices that reading is one question and changing is another. The second one is the subject of the next lesson.

[Back to the lesson](../separating-companies/README.md)

## One Place to Decide

1. Both receive 500, "Something went wrong", with a reference. The policy left without looking for a person, and the function asked for one. The log says it:

```text
AttributeError: 'State' object has no attribute 'person'
```

Nothing leaked, because the only way to know the person passes through the policy. But an error is not a good refusal, and the older test `test_pages_need_a_login` fails and shows the mistake before the visitor does.

2. An example:

- `POST /logout` for anyone is right: it ends only the session of the cookie that arrives, and a person whose session already expired should not receive an error.
- `POST /webhooks/deliveries` says `PARTNER`, which promises that the function checks the caller. Read the function: it does not. It is the flaw `notice-without-a-signature`, open until M07. The table shows the promise, and only the code shows if it is kept.
- `POST /orders/{order_id}/tracking` for both roles is a question for Nortefrio: who really uses it? Fewer people with a function means fewer sessions worth stealing.

A good answer opens the functions of the rules `ANYONE` and `PARTNER`, because nothing else checks those requests.

3. It opens the approval to every supplier, for all their orders, and "this week" is not written anywhere. Each one could set a price and approve it alone. Better: another person of the staff approves, with an account of their own. If there is nobody, the order waits, and Nortefrio needs a second person with this role. A good answer keeps apart who proposes and who approves, and does not lend the password of Carla.

[Back to the lesson](../one-place-to-decide/README.md)

## Abusing a Business Rule

1. With the old method, the test fails: the state was `open` when it was read, and the price of an approved order became 99000. With the new one it passes, because the command looks at the state at the moment of the change.

```text
E       Failed: DID NOT RAISE HTTPException
```

In the running portal, this gap was closed by accident. Each request of a logged-in person first writes the time in the session, and SQLite lets only one connection write at a time, so the requests wait in line. If the session or the database changes, the accident ends. The new command does not depend on it.

2. An example:

| Case | Valid request | Missing rule and place |
|---|---|---|
| (a) | The same coupon in the second order, or twice in the first | One use for each supplier. The table of used coupons accepts each supplier once (`UNIQUE`), so two requests at the same time do not pass either |
| (b) | `quantity=-5`, or 10 boxes of an order of 4, or the same 4 returned twice | From 1 to what was delivered minus what already came back, in the same command that records the return |
| (c) | Bruno reserves every hour of the week, and Ana cannot unload | A limit of open reservations for each company, and each one tied to an approved order |

A good answer has a request that passes every check of type and login, a rule in the words of the business, and a check on the server at the moment of the change.

3. One new line: `"canceled": ("open", "approved")`. The other three functions need nothing. The price and the approval ask for `open`, and the delivery asks for `approved` or `sent`, so they already refuse a state that did not exist when they were written. This is the value of a list of what is allowed. The cancellation itself needs a method, an address with its rule in the policy, and a question for Nortefrio: may a supplier cancel after the approval without telling anyone?

[Back to the lesson](../abusing-a-business-rule/README.md)

## Testing Every Role

1. The whole table is in the file of the stage. These lines are the ones that people most often get wrong:

```python
    ("GET", "/", {VISITOR: {401}, SUPPLIER: OPEN, STAFF: OPEN}),
    ("POST", "/orders/{order_id}/price", {VISITOR: {401}, SUPPLIER: OPEN, STAFF: {403}}),
    ("POST", "/orders/{order_id}/approval", {VISITOR: {401}, SUPPLIER: {403}, STAFF: OPEN}),
    ("POST", "/webhooks/deliveries", {VISITOR: OPEN, SUPPLIER: OPEN, STAFF: OPEN}),
```

The first is 401 for a visitor, although its rule is `ANYONE`: the page only sends the browser to `/orders`, and that one asks for the login. The last one is open because an empty notice receives 422, and not 401. The table shows a flaw that M07 will close, and then this line changes.

2. What we saw, with the file of the stage in place:

- (a) `test_every_role_on_every_address[GET /staff/people-ana]`, and also your test of M00.
- (b) Only `test_no_address_is_missing_from_the_table`. The policy has the rule, and the table has no line. When the person writes the line, they must decide what Ana receives, and the mistake appears.
- (c) No line of the table. Five other tests fail, those that look at the order of another company. The table knows doors, and not owners.

3. An example of the list:

- Table of tests: a new column `auditor`, with `OPEN` in the pages that read orders and `{403}` in everything that changes them. A person with this role in the practice data.
- Policy: `AUDITOR`, added to the rules of the list, the page of an order and the document. `PEOPLE` does not include it by itself, so everything else starts closed.
- `Orders`: its `__init__` gives every order to `staff` and now to `auditor`. Without this, the person sees an empty list.
- Pages: in `order.html`, the button of the approval appears for everyone who is not a supplier. The auditor would see it and receive 403. It needs `person.role == "staff"`.

The most dangerous mistake is to add the auditor to `PEOPLE`, which is quick and opens the comments and the documents for writing. A good answer reads each use of the old roles and does not only add a name.

[Back to the lesson](../testing-every-role/README.md)

## Reviewing Access Control

1. We planted five problems, and the first was the example. These are the other four, in the order that we would choose:

| Place | Proof | Impact | Fix |
|---|---|---|---|
| `remove_booking` | `rosa DELETE "/bookings/3"` answers 200 | Anyone with a login, even Noa, deletes the booking of any carrier, and also one that already arrived | Send this old address to `cancel_booking`, which has the checks |
| `move_booking` | `rosa POST "/bookings/3/move" carrier="Via Norte" hour=17` answers 200 | A driver writes the name of a competitor and moves its truck. Vaccines wait outside | Take the carrier from the login, with `may_reach`, and ignore the field |
| `read_bookings` | `rosa GET "/bookings/1,3"` shows the two | Only the first number is checked. One own booking opens all the others | Check each booking of the list, and refuse all if one fails |
| `read_report` | `rosa GET "/reports/1"` answers 200 | The creation asks for a planner, and the reading does not. The numbers are 1, 2, 3 | Ask for the role in both steps |

Changing data of others comes before reading it, and deleting comes first because it needs nothing but a number. Another order with a reason is also good. Your report is good when:

- Each proof can be copied, run and seen by someone who did not read the code.
- Each impact says who loses what, and not only "unauthorized access".
- Each fix closes the cause. Refusing Noa by name, or the number 3, does not.
- It does not report `opening_hours`, which is public by the rule.

2. An example:

- `POST /bookings/N/cancel`: Rosa with her booking 1 (200), with booking 2, which already arrived (409), with booking 3, of another carrier (404), and with number 9, which does not exist (404, the same text). I found nothing here.
- `POST /reports`: Rosa and Noa (403), Mara (200). I found nothing here.
- Outside this review: the login. The service receives the name of the person ready.

3. One solution is in `fixed.py`, which runs in the same way: `python fixed.py rosa GET "/bookings/1,3"`. Its first two functions:

```python
def list_bookings(person, form):
    # One question for every role, so a role that nobody thought of receives an empty list.
    return 200, [booking for booking in BOOKINGS.values() if may_reach(person, booking)]


def read_bookings(person, form, numbers):
    found = [BOOKINGS.get(int(number)) for number in numbers.split(",")]
    if not all(booking and may_reach(person, booking) for booking in found):
        return MISSING
    return 200, found
```

The normal uses to repeat: Rosa reads, moves and cancels booking 1, Mara moves booking 3 and reads report 1, and Noa reads the opening hours. If one of them stopped, the repair closed too much.

[Back to the lesson](../reviewing-access-control/README.md)

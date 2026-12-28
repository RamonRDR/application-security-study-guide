# The Order of Someone Else

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Prove that a login is not a permission and check the owner of each order

## Prerequisites

[Common Mistakes with JWT](../../m03/mistakes-with-jwt/README.md) and your folder `my-stockgate`, with the fixes of M03. Optional: [authentication and authorization](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m05/authn-vs-authz/README.md) in the HTTP guide.

## Concepts

After M03, the portal knows very well who Ana is. It still does not ask what she may see. Ana opens her order 2, changes the number in the address to 3, and reads the price of Bruno, her competitor. There is no trick and no broken password. The portal did what she asked.

A login answers "who are you?". A permission answers "may you do this, with this order?". The second question needs two things: the person and the record. A function that receives a number from the visitor and does not compare the owner has this flaw. The list of orders was right from the start, and that is why the flaw is easy to miss: the page shows only two links to Ana, and nobody types the third.

One order also has many doors: its page, the comments, the price, the documents and the tracking. Each one receives the same number, so each one needs the same question.

What should the refusal say? "This order is not yours" confirms that it exists. In M01 the team chose 404, with the same text as an order that does not exist. The cost is small: a person who mistypes a number receives no better help.

## Examples

Start the portal, log in as `ana` and open `http://127.0.0.1:8000/orders/3`. Then turn it into a proof. You wrote the first one in M01: in `tests/test_requirements.py`, delete the mark `xfail` that says `T4, waits for M04`. Leave the other mark for now.

That test looks at one door. This one, in `tests/test_security.py`, tries all of them, with an order of Bruno and with one that does not exist:

```python
def test_an_order_of_another_company_looks_like_no_order(log_in):
    ana, bruno = log_in("ana"), log_in("bruno")
    note = {"document": ("note.txt", b"practice")}
    bruno.post("/orders/4/documents", files=note)
    for order in (4, 999):
        answers = [ana.get(f"/orders/{order}"),
                   ana.post(f"/orders/{order}/comments", data={"text": "I was here"}),
                   ana.post(f"/orders/{order}/price", data={"price": "1"}),
                   ana.post(f"/orders/{order}/documents", files=note),
                   ana.get(f"/orders/{order}/document", params={"name": "note.txt"}),
                   ana.post(f"/orders/{order}/tracking", data={"address": "http://127.0.0.1:9/"})]
        assert {(answer.status_code, answer.text) for answer in answers} == {(404, '{"detail":"No such order"}')}
    page = bruno.get("/orders/4").text
    assert "I was here" not in page and "1900 cents" in page
```

Run the tests and see two failures. The good news is in `app/orders.py`: every door already passes through `find_order`. Replace that function:

```python
def find_order(db: sqlite3.Connection, order_id: int, person: sqlite3.Row) -> sqlite3.Row:
    order = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if order is None or (person["role"] != "staff" and order["company"] != person["company"]):
        raise HTTPException(404, "No such order")
    return order
```

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py order-of-another-company
```

## Expected results

Before the fix, the test of M01 shows the flaw, and the second one lists what Ana received. Among pages of HTML, there is the document of Bruno (shortened):

```text
E       assert 200 == 404
E             Extra items in the left set:
E             (200, 'practice')
```

After it, both pass, and the checker reports:

```text
1 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

The commands of this module were run on Linux.

## Common errors

Forgetting the staff, with only `order["company"] != person["company"]`: Carla works for Nortefrio, which owns no order, so she loses all of them. The checker says `this no longer works: the staff opens the order of a supplier`. Comparing after the change: the price is already saved. Taking the company from the form or from a hidden field: Ana writes there what she likes. It must come from the session.

## Safety

Changing a number in an address is easy, and that does not make it allowed. In a system that is not yours, one number may show the data of a real person. Here, two invented companies are enough for the proof.

## Guided activity

1. A colleague put the comparison only in `order_page`, after `find_order`. For each of the six requests of the test, with order 4, predict the status that Ana receives and what Bruno finds in his page later. Then try it, and undo it.
2. Another colleague says: "replace 1, 2, 3 with long random identifiers, and nobody will guess the order of someone else". What does this improve? Give two ways in which Ana could still have the identifier of an order of Bruno.
3. Look at `/profile`, `/mail` and `/second-factor`. They also show private data, and nobody compares an owner there. Why do they not have this flaw?

Compare with the [answer](../answers/README.md#the-order-of-someone-else).

## Summary

A login is not a permission. Whenever a number comes from the visitor, compare the record with the person of the session, at every door of that record and before any change. Give the same answer for "not yours" and "does not exist".

## Navigation

[Guide](../../../README.md) · [Next: Functions Hidden by the Menu](../functions-hidden-by-the-menu/README.md)

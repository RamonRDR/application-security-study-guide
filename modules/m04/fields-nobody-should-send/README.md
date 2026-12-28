# Fields Nobody Should Send

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

List the fields that each form may change and the ones that each answer may show

## Prerequisites

[Functions Hidden by the Menu](../functions-hidden-by-the-menu/README.md).

## Concepts

Ana may open her profile, and she may save it. The function is right for her, and so is the record. But the form has two fields, phone and greeting, and the server accepts four. If she adds `role=staff` to the request, the whole work of the last lesson is lost: the portal asks for the role, and Ana has just written it.

`company` is as valuable as `role`. With another company, Ana reads the orders of Bruno and the new `find_order` agrees with her.

The cause is a shortcut: "copy to the record whatever the form has". It is comfortable, and it opens each new column of the table without anyone deciding. The cure is a list of the fields that this form may change, written by hand.

The same shortcut exists in the other direction. `SELECT *` followed by `dict(row)` sends every column to the other side. Today the feed shows five harmless fields. The day someone adds an internal note to the orders, the note leaves in the next request. So an answer needs its list too. The cost is one more line to change for each new field, and that line is the moment of decision.

## Examples

In `tests/test_requirements.py`, delete the second mark, `T5, waits for M04`, and the line `import pytest`, which nobody uses now. Then add the two directions to `tests/test_security.py`, with the import at the top:

```python
from app.database import connect


def test_the_profile_changes_two_fields(log_in):
    ana = log_in("ana")
    form = {"phone": "555-0199", "greeting": "Hi", "company": "Vale Verde", "name": "bruno", "id": "1"}
    page = ana.post("/profile", data=form).text
    assert "ana, Serra Azul, supplier" in page and "555-0199" in page
    assert "Wooden pallets" not in ana.get("/orders").text


def test_a_new_column_does_not_leave_by_the_feed(portal, visitor):
    db = connect(portal.state.folder)
    db.execute("ALTER TABLE orders ADD COLUMN staff_note TEXT DEFAULT 'pays late'")
    db.close()
    first = visitor.get("/feed/orders", headers={"X-Feed-Key": "practice-feed-key"}).json()[0]
    assert set(first) == {"id", "company", "item", "price", "status"}
```

In `app/people.py`, the parameters of the function become the list. Change the imports, delete the line of `LONGEST_GREETING` and replace `change_profile`:

```python
from typing import Annotated

from fastapi import APIRouter, Form, HTTPException, Request


@router.post("/profile")
def change_profile(db: Database, person: Person, phone: Annotated[str, Form()],
                   greeting: Annotated[str, Form(max_length=200)]) -> Response:
    """These are the two fields that a person may change. Any other one in the form is ignored."""
    if not PHONE.fullmatch(phone):
        raise HTTPException(422, "The phone has digits, spaces and hyphens, such as 555-0100")
    db.execute("UPDATE people SET phone = ?, greeting = ? WHERE id = ?", (phone, greeting, person["id"]))
    return go_to("/profile")
```

In `app/partners.py`, replace the last line of `feed`:

```python
    return [dict(row) for row in db.execute("SELECT id, company, item, price, status FROM orders ORDER BY id")]
```

Run the tests and ask the checker about `role-changed-by-the-profile`.

## Expected results

Before the fix, three tests fail. The one of the feed shows what would leave:

```text
E         Extra items in the left set:
E         'staff_note'
```

After it, these three pass, and the checker finds no problem. But an older test now fails:

```text
FAILED tests/test_security.py::test_the_greeting_does_not_run - assert '{{ 11...
```

The form has two fields and now both are required, as in the page. That test sends only one. The first activity repairs it, and looks for others that did not turn red.

## Common errors

Removing only `role` from the list: `company` stays, and the checker says `the attack still works`. A list of forbidden fields, "everything except the role": the next column is open again. Hiding the field, or making it `readonly` in the page: the page is a suggestion. Giving the whole row to an answer and trusting the screen to show less: whoever reads the answer sees all of it.

## Safety

The proof changes only Ana, in a temporary folder of the test. In a real system, do not "try" to become an administrator to see if it works: you would have power over the data of other people, and a record of having taken it.

## Guided activity

1. In your tests, search for `post("/profile"`. Repair the test that failed. Then find the tests that still pass but receive 422 for a new reason, a missing field, and no longer prove what their name says. How can you prove that they became useless?
2. The portal ignores an unknown field. FastAPI can also [refuse the form](https://fastapi.tiangolo.com/tutorial/request-form-models/) that has one. Give one advantage and one cost of refusing. What would you choose for this form, and for a program that sends orders?
3. Make a table with the columns `name`, `company`, `role`, `phone`, `password` and `second_factor` of `people`. For each one, say who may change it, by which way, and in which pages it may appear.

Compare with the [answer](../answers/README.md#fields-nobody-should-send).

## Summary

Write the list of fields that a form may change and the list that an answer may show. Do not copy a form into a record, or a record into an answer. When a form changes, read the older tests again: a refusal for the wrong reason also looks green.

## Navigation

[Guide](../../../README.md) · [Previous: Functions Hidden by the Menu](../functions-hidden-by-the-menu/README.md) · [Next: Separating Companies](../separating-companies/README.md)

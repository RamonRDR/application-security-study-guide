# Validating at the Border

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Accept only the expected form and say what validation does not solve

## Prerequisites

[Data That Becomes Code](../data-that-becomes-code/README.md).

## Concepts

The border is the point where a value enters your code. **Validating** there means saying which form you accept and refusing the rest before any other line runs. In an API, the usual answer for a value in the wrong form is 422.

Describe what is expected, never what is forbidden:

- **Type and limits:** the number of an order is an integer from 1 to the largest one that the database keeps.
- **Fixed choices:** a delivery is `sent` or `delivered`. The portal already does this one.
- **Shape:** a phone has digits, spaces and hyphens.
- **Length:** every text has a maximum, even a free one.

Validation makes surprises rare, and it does not stop injections. `O'Brien` is a valid name, and a comment may talk about `<b>`. A text can be valid and still be dangerous for one interpreter. Only the separation of the last lesson solves that. The cost of a strict rule is a real person refused by mistake, so use strict rules for numbers and choices, and generous rules for names.

## Examples

Add two tests to `tests/test_security.py` and see them fail:

```python
def test_a_number_that_the_database_cannot_keep(log_in):
    assert log_in("ana").get("/orders/" + "9" * 30).status_code == 422


def test_the_phone_is_a_phone(log_in):
    ana = log_in("ana")
    for phone in ("call me", "555-0100\n", "", "5" * 21):
        assert ana.post("/profile", data={"phone": phone}).status_code == 422
    assert "555-0101" in ana.get("/profile").text
```

In `app/orders.py`, add `Path` and `Query` to the import, and describe the number once, below `router`:

```python
from fastapi import APIRouter, Form, HTTPException, Path, Query, Request, UploadFile
```

```python
# The largest whole number that SQLite keeps. Anything outside these limits is refused with 422.
OrderId = Annotated[int, Path(ge=1, le=2**63 - 1)]
```

Then change `order_id: int` to `order_id: OrderId` in the five functions that have a route. Leave `find_order` as it is: it is called by the code, not by the visitor. In `orders`, limit the search too:

```python
def orders(request: Request, db: Database, person: Person,
           search: Annotated[str, Query(max_length=100)] = "") -> Response:
```

The profile reads its form by hand, so it checks by hand. In `app/people.py`, `import re` at the top, then:

```python
PHONE = re.compile(r"[0-9][0-9 -]{2,18}[0-9]")
```

And in `change_profile`, right after the line that reads `form`:

```python
    if "phone" in form and not PHONE.fullmatch(str(form["phone"])):
        raise HTTPException(422, "The phone has digits, spaces and hyphens, such as 555-0100")
```

## Expected results

Before the change, the number ended in an internal error and the phone was saved:

```text
E       AssertionError: assert 500 == 422
E           AssertionError: assert 200 == 422
```

After it, both tests pass. The check comes before the loop that saves, so a refused form changes nothing. `fullmatch` compares the whole text. With `match` and a `$` at the end, `555-0100` followed by a line break would pass, because [in Python `$` also matches before a final line break](https://docs.python.org/3/library/re.html). And `[0-9]` accepts ten characters, while `\d` accepts the digits of every alphabet.

## Common errors

Trusting `maxlength` or `required` in the page: they help the person who types, and a program that sends the request never sees them. Cutting a long text instead of refusing it: the person believes that everything was saved. Repeating the limits in each function: one of them will be forgotten, so give the rule a name.

## Safety

The test uses a number of 30 digits, because that is enough to pass the limit. Do not test a length limit by sending gigabytes, not even to your own machine.

## Guided activity

1. Two entrances still accept the huge number, both in `app/partners.py`: the address of `tracking` and the JSON that the carrier sends. Write a test for the second one, and fix both. In a Pydantic model, the limits go in `Field(ge=1, ...)`.
2. Choose a maximum length for the greeting and for a comment, with a reason. Test and apply them.
3. Predict: which flaws of M02 does the checker still find after all this? Run it with `M02`.

Compare with the [answer](../answers/README.md#validating-at-the-border).

## Summary

At the border, say which type, limits, choices, shape and length you accept, and refuse the rest with 422. This closes many surprises and no injection: a valid text can still be dangerous for the interpreter that reads it.

## Navigation

[Guide](../../../README.md) · [Previous: Data That Becomes Code](../data-that-becomes-code/README.md) · [Next: SQL Injection in the Portal](../sql-injection-in-the-portal/README.md)

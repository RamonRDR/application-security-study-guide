# Your First Security Test

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Write a test that fails while a flaw is open and passes when it is closed

## Prerequisites

[Following a Request](../following-a-request/README.md). The tests use pytest and its fixtures; for a review, see [fixtures](https://github.com/RamonRDR/software-testing-study-guide/blob/v1.0.0/modules/m03/first-fixture/README.md).

## Concepts

A security test sends a request that should not work, and checks that it did not. It is written from the rule, not from the attack: "a supplier may not open the page of the staff". While the flaw is open, the test fails. When the flaw is closed, it passes, and it stays in the project to warn you if the flaw comes back.

The first failure is the proof, so read why it failed. A test can be green, or red, for a reason that has nothing to do with the flaw. Three habits avoid that:

- Use the right person: someone with a login and without the permission.
- Expect one exact answer, such as 403, and not "anything except 200".
- Check the effect too: the secret is not in the answer, or the data did not change.

## Examples

The fixture `log_in`, in `tests/conftest.py`, creates a portal with new data and returns a client that already logged in. Create the file `tests/test_security.py`:

```python
def test_the_staff_page_is_closed_to_suppliers(log_in):
    answer = log_in("ana").get("/staff/people")
    assert answer.status_code == 403
    assert "555-0100" not in answer.text
```

```bash
python -m pytest -q tests/test_security.py
```

The number `555-0100` is the phone of Carla. Now compare with this other test, which looks similar:

```python
def test_the_staff_page_is_closed(visitor):
    assert visitor.get("/staff/people").status_code != 200
```

## Expected results

The first test fails, and the reason is the flaw: the portal gave the page to Ana.

```text
>       assert answer.status_code == 403
E       assert 200 == 403
E        +  where 200 = <Response [200 OK]>.status_code
```

The second test passes, with the flaw wide open. `visitor` did not log in, so the portal answers 401, which is different from 200. The test proves that a stranger cannot enter, and its name promises much more.

## Common errors

Writing a test that expects the flaw, such as `assert answer.status_code == 200`: it goes red on the day you fix the portal. Testing only with a stranger: most flaws of permission need a person who is inside. Seeing red and going on without reading: a wrong address gives 404, and that is also different from 403.

## Safety

These tests create a portal in the memory of the test, with a temporary folder. They do not touch your folder `data`, and they do not open a port. Never write in a test the address of a system that is not yours: tests run many times, and also on machines of other people.

## Guided activity

The rule: "the price of an order can change only while the order is open". Order 1 is of Serra Azul, costs 12000 cents and is already approved. The form sends the field `price` to `/orders/1/price`.

1. Before you write, choose the status that the portal should answer, and say why.
2. Add to `tests/test_security.py` a test that checks the status and the effect. To send a form, use `ana.post(address, data={"price": "99000"})`.
3. Run it, and copy the line that proves the flaw.

Leave the two tests failing. The next lesson fixes the portal. Compare with the [answer](../answers/README.md#your-first-security-test).

## Summary

Write the rule as a test, with a person who is inside and has no permission, one exact status and one effect. See it fail, and read the reason. Only then do you have a proof.

## Navigation

[Guide](../../../README.md) · [Previous: Following a Request](../following-a-request/README.md) · [Next: Prove, Fix and Check](../prove-fix-and-check/README.md)

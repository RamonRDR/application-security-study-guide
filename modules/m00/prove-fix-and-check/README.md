# Prove, Fix and Check

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Prove a flaw, fix its cause and check that the portal still works

## Prerequisites

[Your First Security Test](../your-first-security-test/README.md), with its two tests failing in `tests/test_security.py`.

## Concepts

The whole guide uses one cycle. You already did the first step:

1. **Prove.** A test fails because the flaw is open.
2. **Fix the cause.** Ask why the attack was possible, and change that. A fix that recognizes one attack leaves the door open for the next one.
3. **Check.** The attack stopped, and everyone else still works. A portal that refuses everything resists every attack and is useless.

For the third step you have two tools. Your tests look from the inside. The checker of the guide looks from the outside: it starts a new copy of your portal, attacks it and then uses it in 13 normal ways. It says what is wrong, and not how to fix it.

## Examples

In the folder `my-stockgate`, with the environment active, ask the checker about the page of the staff:

```bash
python ../application-security-study-guide/practice/check.py staff-page-open-to-suppliers
```

Why was the attack possible? The template hides the link from suppliers, and the function never asks who the person is. The cause is the missing question, so the fix goes in the function. In `app/people.py`, import `HTTPException`:

```python
from fastapi import APIRouter, HTTPException, Request
```

Then put the question in the place of the comment `PLANTED FLAW: staff-page-open-to-suppliers`:

```python
    if person["role"] != "staff":
        raise HTTPException(403, "Only the staff")
```

Run the test of the last lesson and the checker again:

```bash
python -m pytest -q tests/test_security.py -k staff
python ../application-security-study-guide/practice/check.py staff-page-open-to-suppliers
```

## Expected results

Before the fix, the checker reports:

```text
problem: staff-page-open-to-suppliers: the attack still works
1 flaw(s) attacked, 13 normal use(s): 1 problem(s).
```

After it, the test passes, and the checker reports:

```text
1 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

See what it says about three fixes that look reasonable and are wrong:

| Wrong fix | The checker |
|---|---|
| Refuse the person of your test: `if person["name"] == "ana"` | `the attack still works`, because Bruno enters |
| Close the page for everyone | `this no longer works: the staff reads the phone of each person` |
| Forget the import of `HTTPException` | `the attack caused an internal error: GET /staff/people` |

The last one deserves attention. The data did not leak, but only because the code broke. A defense that works by accident disappears by accident.

## Common errors

Fixing before proving: you do not know if you closed something. Changing the test until it passes: the rule decides, not the code. Reading "0 problem(s)" as "the portal is secure": it means that these attacks and these uses gave the expected result, and nothing else. The activity shows a wrong fix that the checker accepts.

## Safety

The checker runs your code, on `127.0.0.1` and with temporary data, so use it only with code that you wrote or read. Do not change its files to attack another address.

## Guided activity

Now do the cycle alone, with `price-changed-after-the-approval`. Your test from the last lesson is already the proof.

1. Fix the cause in `change_price`, in `app/orders.py`. The function `find_order` returns the order, with its `status`. Run all the tests and the checker.
2. A colleague fixed it with `if order["status"] == "approved":`. The checker finds no problem. Which order can still change its price? Look at the values of `status` in `app/partners.py`.
3. Write the test that catches the fix of your colleague. The carrier changes a status with `visitor.post("/webhooks/deliveries", json={"order": 1, "status": "sent"})`.

Compare with the [answer](../answers/README.md#prove-fix-and-check). Keep `my-stockgate`: the next modules continue from it.

## Summary

Prove with a test that fails, fix the cause and check both sides: the attack stopped, and people still work. Prefer a rule that says what is allowed to a list of what is forbidden. A checker finds what it knows, so your own tests still matter.

## Navigation

[Guide](../../../README.md) · [Previous: Your First Security Test](../your-first-security-test/README.md)

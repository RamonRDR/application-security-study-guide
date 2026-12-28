# Testing Every Role

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Generate the tests from a table of roles and routes and catch a new route without a rule

## Prerequisites

[Abusing a Business Rule](../abusing-a-business-rule/README.md). Optional: [testing authentication](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m07/testing-auth/README.md) in the FastAPI guide.

## Concepts

The policy has 28 rules, and there are three kinds of visitor: nobody, a supplier and the staff. That makes 84 questions, and your tests ask only a few of them. Nobody writes the others by hand, and a rule changed by mistake, from `STAFF` to `PEOPLE`, is one word in a long file.

The idea is to write a table and let pytest make the tests. Each line has an address and the answer that each role should receive. Two decisions make the table useful:

- **It is written by hand.** If the test took the rules from `policy.py`, it would compare the file with itself. A wrong rule would become a wrong expectation, and the test would be green.
- **Another test looks for what is missing.** It asks the application for its real list of addresses and compares it with the table and with the policy. A new address makes it fail, until someone decides who may use it.

The cost: a change of rule is written twice. Here the repetition is the defense, because one mistake would have to happen in the same way in two places.

## Examples

Create `tests/test_access.py`, with only four addresses for now:

```python
import pytest
from fastapi.routing import iter_route_contexts

from app import policy

# The door opened. What the function did with an empty request does not matter here.
OPEN = {200, 404, 422}
ALL = {"nobody": OPEN, "ana": OPEN, "carla": OPEN}
PEOPLE = {"nobody": {401}, "ana": OPEN, "carla": OPEN}
TABLE = [
    ("GET", "/health", ALL),
    ("GET", "/orders", PEOPLE),
    ("GET", "/staff/people", {"nobody": {401}, "ana": {403}, "carla": OPEN}),
    ("GET", "/feed/orders", {"nobody": {401}, "ana": {401}, "carla": {401}}),
]


@pytest.mark.parametrize("who", ["nobody", "ana", "carla"])
@pytest.mark.parametrize("method, path, expected", TABLE, ids=[f"{method} {path}" for method, path, _ in TABLE])
def test_every_role_on_every_address(visitor, log_in, method, path, expected, who):
    browser = visitor if who == "nobody" else log_in(who)
    assert browser.request(method, path.replace("{order_id}", "2")).status_code in expected[who]


def test_no_address_is_missing_from_the_table(portal):
    found = {(method, route.path) for route in iter_route_contexts(portal.routes) for method in route.methods or ()}
    assert found == {(method, path) for method, path, _ in TABLE}
    assert {f"{method} {path}" for method, path in found} == set(policy.RULES)
```

The line of the feed looks strange. No role enters, not even the staff, because that address asks for a key, and a person has none.

`iter_route_contexts` gives the real addresses, also the ones that come from routers. FastAPI [added it](https://github.com/fastapi/fastapi/pull/15785) for programs that need this list, because the structure of `routes` is an internal detail. We did not find a page about it in the main documentation, so it may change: if an update of FastAPI breaks this test, look there first.

```bash
python -m pytest -q tests/test_access.py
```

## Expected results

Four lines became twelve tests, and they pass. The other test names the addresses without a line (shortened):

```text
E         Extra items in the left set:
E         ('POST', '/orders/{order_id}/price')
E         ('POST', '/webhooks/deliveries')
E         ('GET', '/profile')
1 failed, 12 passed in 0.31s
```

The first activity completes the table. The file of the stage, with the whole table and some more tests, ran 94 tests in about 2 seconds on our machine.

## Common errors

Expecting exactly 200 everywhere: an empty form receives 422, and the test would speak of the form and not of the door. Accepting "anything except 403": a 500 would pass. Filling the table by copying what the portal answers: you write down the flaws as if they were rules. Thinking that this table is enough: it uses one order of the company of Ana, so it says nothing about the orders of Bruno.

## Safety

These tests send every request to every address, also the ones that change data. That is safe because each test has its own temporary folder. Never point such a table at a system in use, not even your own: one of the lines closes sessions, and another approves an order.

## Guided activity

1. Complete the table, until `test_no_address_is_missing_from_the_table` passes. Decide each line from what Nortefrio wants, without opening `policy.py`. When a test fails, ask first which side is wrong. Then compare with the stage, and keep its file, which also has the fields and the states:

```bash
cp ../application-security-study-guide/stockgate/0.4/tests/test_access.py tests/
python -m pytest -q
```

2. For each mistake, predict which test notices it, and then try: (a) the rule of `GET /staff/people` becomes `PEOPLE`; (b) someone creates `GET /staff/export`, with the phones, and gives it the rule `PEOPLE` in the policy; (c) in `app/store.py`, the rule of the supplier becomes `1 = 1`.
3. Nortefrio wants a role `auditor`, who reads every order and changes nothing. Before any code, write the list of what changes: in the table of tests, in the policy, in `Orders` and in the pages. Which mistake would be the most dangerous?

Compare with the [answer](../answers/README.md#testing-every-role).

## Summary

Write by hand a table of roles and addresses, let it make the tests, and add one test that compares it with the real addresses. A new function then starts with a red test and a decision. The company, the fields and the states still need their own tests.

## Navigation

[Guide](../../../README.md) · [Previous: Abusing a Business Rule](../abusing-a-business-rule/README.md) · [Next: Reviewing Access Control](../reviewing-access-control/README.md)

# One Place to Decide

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Move the scattered permission checks to one policy that refuses by default

## Prerequisites

[Separating Companies](../separating-companies/README.md). Optional: [scopes and roles](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m06/scopes-and-roles/README.md) in the FastAPI guide.

## Concepts

"Who may do what in this portal?" Nobody can answer today without reading every function. Three of them have an `if` about the role, many ask only for a login by receiving `Person`, and some ask for nothing. Is `/health` open on purpose, or did someone forget? The code does not say.

The problem is the default. A new function without any check is open, so forgetting means opening. A policy turns this around: one table has a rule for each address, one function reads it before everything else, and an address that is not in the table is refused. Forgetting now means closing, and the person who forgot notices at the first try. OWASP puts this rule, deny by default, in its [advice on access control](https://top10.owasp.org/2025/A01_2025-Broken_Access_Control/).

The table answers one question only: may this kind of person use this address? Three questions, three places:

| Question | Place |
|---|---|
| May this role use this address? | `app/policy.py` |
| Which orders does this person reach? | `Orders`, in `app/store.py` |
| Which fields may the form change? | The parameters of each function |

The cost: each new address needs a line in another file, and a mistake in one function now affects every page. That is why this file is small and has many tests.

## Examples

The proof creates a function that somebody forgot to protect. In `tests/test_security.py`:

```python
def test_an_address_without_a_rule_is_refused(portal, visitor, log_in):
    @portal.get("/new")
    def new():
        return "forgotten"

    assert visitor.get("/new").status_code == 401
    assert log_in("carla").get("/new").status_code == 403


def test_the_description_of_the_portal_is_off(visitor):
    assert [visitor.get(path).status_code for path in ("/docs", "/redoc", "/openapi.json")] == [404] * 3
```

The table has 28 rules, so copy the file and then read it:

```bash
cp ../application-security-study-guide/stockgate/0.4/app/policy.py app/
```

These are three of its rules and the whole function that decides:

```python
    "GET /health": ANYONE,
    "GET /staff/people": STAFF,
    "GET /feed/orders": PARTNER,


def check_access(request: Request, db: Database) -> None:
    """Run before every function of the portal, because main.py gives it to the whole application."""
    rule = RULES.get(f"{request.method} {request.scope['route'].path}")
    if rule in (ANYONE, PARTNER):
        return
    person = sessions.find_person(db, request)
    if person is None:
        raise HTTPException(401, "Log in first")
    if rule is None or person["role"] not in rule:
        raise HTTPException(403, "You may not do this")
    request.state.person = person
```

`PARTNER` is only a note for the reader: that function proves by itself who is calling. Now connect it. The policy needs `Database`, and `app/access.py` will need the policy, so move that line from `app/access.py` to the end of `app/database.py`, with its imports:

```python
from typing import Annotated
from fastapi import Depends, Request

Database = Annotated[sqlite3.Connection, Depends(database, scope="function")]
```

In `app/access.py`, import it, and replace `current_person`. The other files may go on importing `Database` from here:

```python
from app.database import Database, hash_password


def current_person(request: Request) -> sqlite3.Row:
    """The person that policy.py already accepted for this address."""
    return request.state.person
```

In `app/main.py`, give the function to the [whole application](https://fastapi.tiangolo.com/tutorial/dependencies/global-dependencies/) and switch off the pages that describe it:

```python
from fastapi import Depends, FastAPI, Request
from app.policy import check_access

    app = FastAPI(title="Stockgate", version=__version__, openapi_url=None, dependencies=[Depends(check_access)])
```

Last, delete the three old `if person["role"]` with their `raise`, in `staff_people`, `change_price` and `approve`. The last two no longer need the parameter `person`. Run the tests.

## Expected results

Before the policy, the forgotten function answers everyone:

```text
E       AssertionError: assert 200 == 401
```

After it, the two tests pass, and one of M02 fails, `test_an_error_keeps_its_details_in_the_log`:

```text
E       assert 401 == 500
```

This is the best proof of the lesson. That test creates the address `/broken`, and nobody wrote a rule for it, so the policy did its work. Give the test a rule, which `monkeypatch` removes at the end:

```python
from app import clock, policy


def test_an_error_keeps_its_details_in_the_log(portal, visitor, caplog, monkeypatch):
    monkeypatch.setitem(policy.RULES, "GET /broken", policy.ANYONE)
```

The rest of that function stays. Now everything passes, and the checker still accepts the two flaws that you closed.

## Common errors

Adding "allow if there is no rule" so that the tests pass: it brings back the old default. Comparing the text of the address, such as `startswith("/staff")`: a new page of the staff in another place escapes, and small differences in the text do too. The policy uses the route that FastAPI already chose. Putting the company in this table: the rule would need the order, and it does not have it.

## Safety

Switching off `/docs` is not what protects the portal: the addresses can still be guessed, and each one now has its rule. It only stops giving a map to strangers. If other teams need the description, keep it, with a rule that asks for a login.

## Guided activity

1. Someone writes `"GET /mail": ANYONE` by mistake. Predict what a visitor without a login receives, and what Ana receives. Try it, read the log and undo it.
2. In the table, find the rules that you would question in a review. For each one, write why it is right, or what you would change. Look at least at `POST /logout`, `POST /webhooks/deliveries` and `POST /orders/{order_id}/tracking`.
3. A colleague asks: "Carla is on holiday, so let Ana approve her own orders this week", and proposes the rule `"POST /orders/{order_id}/approval": PEOPLE`. What does this open, and to whom? Propose another way.

Compare with the [answer](../answers/README.md#one-place-to-decide).

## Summary

Write who may use each address in one table, read it before every function, and refuse what is not there. Then a forgotten rule is a closed door and a complaint, and not a leak. The table does not know orders, so the question of the company stays in `Orders`.

## Navigation

[Guide](../../../README.md) · [Previous: Separating Companies](../separating-companies/README.md) · [Next: Abusing a Business Rule](../abusing-a-business-rule/README.md)

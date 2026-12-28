# Orders Only for Their Owner

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Make every route of an order service check who owns the order.

**Level:** Junior · **Time:** 4-5 hours · **Before:** [The Order of Someone Else](../../modules/m04/the-order-of-someone-else/README.md)

## Context

A bicycle shop has an API for its repair orders. The customers use it from their phones, to follow a repair, leave a note, cancel it, book the pickup and download a file with their lines. Rita, the attendant, uses the same API and works with the repairs of everyone.

Each route was written on a different day, and each one remembers the owner in its own way, or does not. Ines wrote to the shop: she received the message "your repair was cancelled", and she cancelled nothing.

Your job is to answer one question in one place: which repairs may this person reach?

## Requirements

1. A customer reaches only their own repairs, in every route. The attendant, with the role `shop`, reaches all of them.
2. A repair of someone else answers exactly like one that does not exist: 404 and `{"detail": "No such repair"}`. This is also true when its status would not allow the action.
3. A refused request changes nothing.
4. In `GET /repairs`, the filters `status` and `customer` only take lines away. For a customer, `customer` with the name of someone else gives an empty list.
5. `GET /repairs.csv` has the lines that the person reaches, with the same columns as today.
6. `POST /repairs/{id}/cancel` goes on accepting the body `{"customer": "ines"}`, because the old page sends it. The name in it decides nothing.
7. `POST /pickups` books all the repairs of the list or none of them.
8. The other rules stay: 401 without a known token, 409 when the status does not allow the action, and 403 for a customer in `POST /repairs/{id}/status`.

## Start

Run both commands in the folder of the guide, with the environment of your Stockgate active. The first one creates the project beside the guide. The second one checks it as many times as you want, and never changes it:

```bash
python practice/exercise.py start m09/orders-only-for-their-owner ../orders-only-for-their-owner
python practice/exercise.py check m09/orders-only-for-their-owner ../orders-only-for-their-owner
```

In the new folder, `python -m app` starts the service at `http://127.0.0.1:8010`, and Ctrl+C stops it. What it saves stays in the folder `data`. Stop the service and delete this folder to begin again.

The exercise begins after the login, so the tokens are fixed and only for practice: `practice-ines`, `practice-tomas` and `practice-rita`. The file `app/people.py` is right. With the service running, open Python in another terminal, with the same environment, and ask as Ines for a repair of Tomas:

```python
import httpx2
ines = httpx2.Client(base_url="http://127.0.0.1:8010", headers={"Authorization": "Bearer practice-ines"})
print(ines.get("/repairs/2").text)
```

Before you change anything, write a table with the seven routes and, for each one, where the owner is checked: before the change, after it, against what, or never.

## What the checker sees

The checker asks as Ines for what belongs to Tomas, in every route, and looks at the data afterwards, because a refusal may come too late. It compares the refusals with the ones of a repair that does not exist. Then Ines, Tomas and Rita do their normal work.

It cannot see if the rule is in one place or copied seven times: both pass. The rubric asks this. Compare with the [solution](solution/README.md) at the end.

## Rubric

| Criterion | Needs work | Good | Very good |
|---|---|---|---|
| Place of the rule | A comparison in each route | One function that every route calls | A route cannot reach a repair without the rule |
| Moment | Some check comes after the change | Every check comes before | The check and the change are one command or one transaction |
| Source of the identity | A name of the request decides something | Only the token decides | The fields that decide nothing are gone or explained |
| Refusals | They tell that the repair exists | They are equal to an absent one | Also when the status is wrong and when the list is mixed |

## Extensions

1. The shop opens a second house, and each attendant may see only the repairs of their own house. Where does your code change?
2. A colleague will write a new route next month. Propose a test that fails if this route forgets the owner, without knowing the route today.

---

[Guide](../../README.md) · [Solution](solution/README.md) · [Previous: Search without Injection](../search-without-injection/README.md) · [Next: Comments without Scripts](../comments-without-scripts/README.md)

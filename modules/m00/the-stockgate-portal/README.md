# The Stockgate Portal

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Find your way around the stages of Stockgate and its list of planted flaws

## Prerequisites

[Permission and Limits](../permission-and-limits/README.md) and the files of this guide on your machine: `git clone https://github.com/RamonRDR/application-security-study-guide.git`. You will only read them in this lesson.

## Concepts

Nortefrio is a fictional company that buys from many suppliers. Its portal, Stockgate, lets each supplier see its orders, comment, change a price and send documents. The staff sees everything. You received this portal from a team that no longer exists, and it works. It also has 22 flaws, planted on purpose.

| Person | Company | Role |
|---|---|---|
| `carla` | Nortefrio | `staff` |
| `ana` | Serra Azul | `supplier` |
| `bruno` | Vale Verde | `supplier` |

Ana and Bruno compete with each other. Most attacks of this guide are one of them trying to see or change what belongs to the other. Each password is the name followed by `-practice`.

The folder `stockgate` has four things to know:

- **Stages:** `0.1` has every flaw open. Later modules add stages, up to 1.0, and each one is a complete copy with more flaws fixed. A stage is the solution of its module and the start of the next.
- **List:** [`flaws.json`](../../../stockgate/flaws.json) gives each flaw an ID, the module that teaches it, the stage that fixes it and its category in the [OWASP Top 10 of 2025](https://owasp.org/Top10/2025/), a public list of common risks of web applications.
- **Marks:** in the code, a comment `PLANTED FLAW:` with the ID shows where each flaw is.
- **Attacks:** `attacks.py` has one small attack for each flaw. Read one only after you tried yours.

## Examples

This is one line of `flaws.json`:

```json
{"id": "order-of-another-company", "module": "M04", "fixedIn": "0.4", "owasp": "A01:2025"}
```

And this is the mark in `stockgate/0.1/app/orders.py`:

```python
def find_order(db: sqlite3.Connection, order_id: int, person: sqlite3.Row) -> sqlite3.Row:
    order = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if order is None:
        raise HTTPException(404, "No such order")
    # PLANTED FLAW: order-of-another-company (it never compares the order with the person)
    return order
```

## Expected results

Together they say: any person with a login can open any order, because the function never uses `person`. Module M04 teaches it, and stage 0.4 fixes it. The category A01 is Broken Access Control. In 0.4 the mark will be gone, and the same attack must fail.

## Common errors

Reading the 22 marks in one day and fixing them all: each module explains a cause, and the fix without the cause does not help you in another system. Believing that the list is complete: it has the flaws that we planted. If you find another one, [SECURITY.md](../../../SECURITY.md) says how to tell us.

## Safety

Never put Stockgate on a server, not even "for five minutes". Every stage refuses requests that do not come from your own machine, and the flaws that could reach the rest of your machine are limited: templates run in a closed environment, and an upload never leaves its folder. These are protections of the practice, not a reason to publish it.

## Guided activity

Use only `stockgate/flaws.json` and the folder `stockgate/0.1`.

1. Which module teaches the most flaws, and which stage fixes the most?
2. In which file and function is `price-changed-after-the-approval`? Say in one sentence what the function does not check.
3. One mark is not in a `.py` file. Which one, and why is it there?
4. One category from A01 to A10 has no planted flaw. Which one? Look for its name in the list of OWASP and think of a reason.

Compare with the [answer](../answers/README.md#the-stockgate-portal).

## Summary

Stockgate works and has 22 known flaws. The list says what they are, the marks say where, the attacks prove them, and each stage has fewer. Three people are enough to try them: one of the staff and two suppliers who compete.

## Navigation

[Guide](../../../README.md) · [Previous: Permission and Limits](../permission-and-limits/README.md) · [Next: Preparing the Environment](../preparing-the-environment/README.md)

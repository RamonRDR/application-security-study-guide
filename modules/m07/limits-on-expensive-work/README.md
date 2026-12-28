# Limits on Expensive Work

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Find the request that costs the most and limit it before it stops the service

## Prerequisites

[Signed Webhooks](../signed-webhooks/README.md).

## Concepts

An attacker does not always want your data. Sometimes it is enough that nobody can work. And no attacker is needed: a slow carrier on a busy Monday does the same. The question is what one cheap request makes the server do.

In the portal, three requests cost much more than the others:

| Request | What it spends | Limit |
|---|---|---|
| A login, also a wrong one | Processor and 16 MB, by our choice in M06 | 4 at the same time |
| A tracking page | A thread that waits for up to some seconds | 4 at the same time |
| A huge body | The disk, before our code sees the file | About 5 MB |

The functions of the portal share [40 threads](https://www.starlette.dev/threadpool/). When 40 people wait for the same slow carrier, the page of orders has no thread left. So each expensive work receives a few places. Who finds none waits a little, and then receives [503 with `Retry-After`](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/503): "not now". It is better to refuse some than to stop for all.

There is one more thing that a request can hold: the database. SQLite accepts one writer at a time, and each visit writes the hour of its session. While `tracking` waits for the carrier with that change open, nobody else can write. So it saves first and calls later.

## Examples

First measure. With the portal running, in another terminal:

```bash
python ../application-security-study-guide/practice/m07/limits-on-expensive-work/measure.py
```

It makes one request of each kind, five times, and then 60 wrong logins together, with names that do not exist. Write down the numbers. The proof, in `tests/test_security.py`:

```python
import sqlite3

from app import limits


def test_a_huge_request_is_refused(visitor, log_in, monkeypatch):
    ana = log_in("ana")
    monkeypatch.setattr(limits, "LARGEST_BODY", 5000)
    assert send(ana, "large.pdf", PDF + b"a" * 5000) == 413
    assert visitor.post("/webhooks/deliveries", content=b"a" * 6000).status_code == 413


def test_expensive_work_waits_for_its_turn(visitor, log_in, monkeypatch):
    ana, form = log_in("ana"), {"name": "ana", "password": "ana-practice"}
    busy = limits.Turns(places=1, seconds=0)
    monkeypatch.setattr("app.access.PASSWORDS", busy)
    monkeypatch.setattr("app.partners.OUTGOING", busy)
    with busy.one():
        answer = visitor.post("/login", data=form)
        assert (answer.status_code, answer.headers["retry-after"]) == (503, "5")
        assert track(ana, "https://tracking.example/").status_code == 503
        assert ana.get("/orders").status_code == 200
    assert visitor.post("/login", data=form).status_code == 200


def test_a_slow_carrier_does_not_hold_the_database(portal, log_in, monkeypatch):
    def read_page(address):
        with closing(sqlite3.connect(portal.state.folder / "stockgate.db", timeout=0)) as other, other:
            other.execute("UPDATE orders SET item = 'Changed during the call' WHERE id = 2")
        return "slow"

    ana = log_in("ana")
    monkeypatch.setattr("app.partners.read_page", read_page)
    assert track(ana, "https://tracking.example/").status_code == 200
    assert "Changed during the call" in ana.get("/orders").text
```

Add this to `app/limits.py`, with the imports at the top:

```python
import threading
from collections.abc import Iterator
from contextlib import contextmanager

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app import clock, documents

# The largest document, and some space for the rest of the form.
LARGEST_BODY = documents.LARGEST + 100_000


class Turns:
    """A few places for a kind of work. Who finds none waits a little, and then receives 503."""

    def __init__(self, places: int, seconds: float) -> None:
        self.places, self.seconds = threading.BoundedSemaphore(places), seconds

    @contextmanager
    def one(self) -> Iterator[None]:
        if not self.places.acquire(timeout=self.seconds):
            raise HTTPException(503, "The portal is busy. Try again in a moment", {"Retry-After": "5"})
        try:
            yield
        finally:
            self.places.release()


# Each password costs 16 MB of memory and a processor. Each call to a carrier can hold a thread for seconds.
PASSWORDS = Turns(places=4, seconds=5)
OUTGOING = Turns(places=4, seconds=1)


class LimitBody:
    """Refuse a body that is too large before it fills the disk. The parser of forms has no limit for a file."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        received = 0

        async def counted() -> Message:
            nonlocal received
            message = await receive()
            received += len(message.get("body", b""))
            if received > LARGEST_BODY:
                raise HTTPException(413, "The request is too large")
            return message

        await self.app(scope, counted, send)
```

In `app/access.py`, import `PASSWORDS` from `app.limits`. In `login`, the line of `check_password` becomes the first part. In `reset`, the line of `UPDATE people` becomes the second:

```python
    with PASSWORDS.one():
        right = check_password(password, person["password"] if person else None)
```

```python
    with PASSWORDS.one():
        new = hash_password(password)
    db.execute("UPDATE people SET password = ? WHERE id = ?", (new, person["id"]))
```

In `app/partners.py`, import `OUTGOING` from `app.limits`. In `tracking`, the lines `try:` and `text = read_page(address)` become:

```python
    # Give the database back before the call. While this request holds it, nobody else can write.
    db.commit()
    try:
        with OUTGOING.one():
            text = read_page(address)
```

In `app/main.py`, import `LimitBody` from `app.limits`, and put this below `carriers()`:

```python
    app.add_middleware(LimitBody)
```

Run the tests, start the portal again and measure once more.

## Expected results

Before, on our Linux machine with 4 processors:

```text
GET /health        1.6 ms
GET /orders        2.3 ms
GET /orders/1      2.3 ms
POST /login      163.3 ms
60 logins together: {401: 60}, in 3.0 s
ana waited 1.7 s for her orders
```

And after:

```text
GET /health        1.4 ms
GET /orders        1.9 ms
GET /orders/1      2.2 ms
POST /login      149.0 ms
60 logins together: {401: 60}, in 2.6 s
ana waited 0.9 s for her orders
```

A login costs about 70 times a page of orders. The logins did not become faster: the processors do the same work. What changed is Ana. In three runs she waited 1.2 to 1.7 seconds before, and 0.8 to 0.9 after. She still waits, because the logins that stand in line also hold threads. Your numbers will be different. The three tests failed before the change, one of them with this message:

```text
sqlite3.OperationalError: database is locked
```

## Common errors

Making the password hash faster to win time: the attacker of M06 also wins. Putting the limit only on the size of the document, after the form was read: the disk already received everything. Forgetting to give the place back after an error: after four errors, nobody enters, and that is why `one` uses `finally`. Waiting without an end for a place: the line of people becomes the new problem.

## Safety

The program sends 60 requests, only to `127.0.0.1`. Do not measure a system that is not yours, and do not measure a real one of your team without telling the people who take care of it. To the service, a test of load and an attack look the same.

## Guided activity

1. Predict what `measure.py` shows with `PASSWORDS = Turns(places=1, seconds=5)`, using the time of one login. Try it, and put the 4 back.
2. The portal now runs as 8 processes, behind a proxy. How many logins are calculated at the same time? For each limit (places, size of the body, tries of a password), say if it should live in the portal, in the proxy or in both.
3. Delete `db.commit()` from `tracking` and run the tests. Then describe what Bruno sees in the real portal while the carrier of Ana is slow.

Compare with the [answer](../answers/README.md#limits-on-expensive-work).

## Summary

Measure which request makes the server work the most. Give it a few places, a short wait and a clear refusal. Limit the body before it is stored, and hold nothing that others need while you wait for someone outside.

## Navigation

[Guide](../../../README.md) · [Previous: Signed Webhooks](../signed-webhooks/README.md) · [Next: Failing Safely](../failing-safely/README.md)

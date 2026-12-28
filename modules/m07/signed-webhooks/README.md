# Signed Webhooks

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Accept a notice only when it is signed, recent and new

## Prerequisites

[A Safe Outgoing Client](../a-safe-outgoing-client/README.md). Optional: [webhooks](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m06/webhooks/README.md) in the HTTP guide.

## Concepts

This was the first threat of your model in M01. Anyone who knows the address `/webhooks/deliveries` sends `{"order": 1, "status": "delivered"}`, and an order that never left looks delivered. The carrier is a program. It has no session, and its address on the network can change. So each notice must carry its own proof.

The two sides share a key, and the carrier sends an HMAC, as you chose in M06. We use the headers of [Standard Webhooks](https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md), so that nobody invents a format: `webhook-id`, `webhook-timestamp` and `webhook-signature`. The portal asks three questions:

- **Is it signed?** The HMAC covers the identifier, the time and the body, joined with dots. It covers the exact bytes of the body, so we calculate before any parser touches them.
- **Is it recent?** A signature is valid forever. The time is not: we accept five minutes of difference.
- **Is it new?** Inside these five minutes, a copy is still good. So the portal writes each identifier down and does the work only once.

The identifier and the change of the order are saved in the same transaction. If the change is refused, the identifier is not used, and the carrier may try again later. A repeated notice receives 200, because an error would make the carrier send it again.

The signature proves who sent the notice. It does not prove that the box arrived. The rules of M04 about the states still run after it.

## Examples

The tests need to sign as the carrier does. In `tests/conftest.py`, add the imports to the others, and the rest at the end:

```python
import base64
import hmac
import json

from app import clock

CARRIER_KEY = secrets.token_urlsafe(32)


def signed(notice, identifier="notice-1", key=CARRIER_KEY, moment=None):
    """What the carrier sends. It has its own code, so a mistake in the portal is not repeated here."""
    body, when = json.dumps(notice).encode(), str(clock.now() if moment is None else moment)
    seal = base64.b64encode(hmac.digest(key.encode(), f"{identifier}.{when}.".encode() + body, "sha256")).decode()
    return {"content": body, "headers": {
        "webhook-id": identifier, "webhook-timestamp": when, "webhook-signature": "v1," + seal}}


@pytest.fixture
def carrier_notice():
    return signed
```

In the fixture `portal`, below the other `setenv`:

```python
    monkeypatch.setenv("STOCKGATE_CARRIER_KEYS", CARRIER_KEY)
```

The proof, in `tests/test_security.py`:

```python
def test_a_notice_is_signed_recent_and_new(visitor, log_in, carrier_notice):
    def deliver(notice):
        answer = visitor.post("/webhooks/deliveries", **notice)
        return answer.status_code, answer.json().get("status")

    delivered = {"order": 1, "status": "delivered"}
    good = carrier_notice(delivered)
    refused = [
        {"content": good["content"]},
        {**good, "content": good["content"].replace(b"1", b"3")},
        {**good, "headers": {**good["headers"], "webhook-id": "notice-2"}},
        carrier_notice(delivered, key="k" * 32),
        carrier_notice(delivered, moment=clock.now() - 6 * 60),
    ]
    assert [deliver(notice)[0] for notice in refused] == [401] * 5
    assert "12000 cents, approved" in log_in("ana").get("/orders/1").text
    assert [deliver(good), deliver(good)] == [(200, "received"), (200, "already received")]


def test_a_refused_change_does_not_use_the_notice(visitor, log_in, carrier_notice):
    notice = carrier_notice({"order": 2, "status": "sent"})
    assert visitor.post("/webhooks/deliveries", **notice).status_code == 409
    log_in("carla").post("/orders/2/approval", data={"price": "3500"})
    assert visitor.post("/webhooks/deliveries", **notice).json() == {"status": "received"}
```

In `app/settings.py`, add `CARRIER_KEYS = "STOCKGATE_CARRIER_KEYS"` beside `CARRIERS`. Then create `app/signatures.py`:

```python
"""Notices of the carrier: signed, recent and new.

The headers are the ones of Standard Webhooks (https://www.standardwebhooks.com). The signature covers the
identifier, the time and the body, so none of them can change on the way.
"""
import base64
import hmac
import sqlite3

from fastapi import HTTPException, Request

from app import clock
from app.settings import CARRIER_KEYS, is_one_of, keys

# How far the two clocks may be from each other.
TOLERANCE = 5 * 60
LONGEST_ID = 100


def sign(key: str, notice: str, moment: str, body: bytes) -> str:
    text = f"{notice}.{moment}.".encode() + body
    return "v1," + base64.b64encode(hmac.digest(key.encode(), text, "sha256")).decode()


async def signed_notice(request: Request) -> tuple[str, bytes]:
    """Return the identifier and the body, exactly as they were signed. Nothing reads the body before this."""
    notice, moment = request.headers.get("webhook-id", ""), request.headers.get("webhook-timestamp", "")
    body = await request.body()
    # The sender may put more than one signature here, while a key takes the place of another.
    sent = request.headers.get("webhook-signature", "").split()[:5]
    expected = [sign(key, notice, moment, body) for key in keys(CARRIER_KEYS)]
    if not any([is_one_of(signature, expected) for signature in sent]):
        raise HTTPException(401, "Wrong signature")
    # From here on, the carrier wrote these texts.
    if not notice or len(notice) > LONGEST_ID or not moment.isdecimal() or len(moment) > 12 \
            or abs(clock.now() - int(moment)) > TOLERANCE:
        raise HTTPException(401, "Old or incomplete notice")
    return notice, body


def is_new(db: sqlite3.Connection, notice: str) -> bool:
    """Write the identifier down. It is saved together with the change, or neither of them is."""
    done = db.execute("INSERT INTO notices (id, at) VALUES (?, ?) ON CONFLICT DO NOTHING", (notice, clock.now()))
    return done.rowcount == 1
```

In `app/partners.py`, import `Depends` from `fastapi`, `ValidationError` from `pydantic`, and `is_new` and `signed_notice` from `app.signatures`. Replace `delivery`:

```python
@router.post("/webhooks/deliveries")
def delivery(db: Database, signed: Annotated[tuple[str, bytes], Depends(signed_notice)]) -> dict[str, str]:
    """The carrier calls this address when a delivery changes."""
    identifier, body = signed
    try:
        notice = Delivery.model_validate_json(body)
    except ValidationError:
        raise HTTPException(422, "The notice needs an order and a status") from None
    if not is_new(db, identifier):
        # The carrier did not receive our first answer. The work is done, so it can stop trying.
        return {"status": "already received"}
    record_delivery(db, notice.order, notice.status)
    return {"status": "received"}
```

In `app/database.py`, add this below `DOCUMENTS`, change `FORMAT` to 7, and use `TABLES + DOCUMENTS + NOTICES +` in `prepare`. The second part goes into `upgrade`, after the step of version 5:

```python
NOTICES = "CREATE TABLE notices (id TEXT PRIMARY KEY, at INTEGER NOT NULL);"
```

```python
        if version == 6:
            connection.execute(NOTICES)
            version = 7
```

In `app/retention.py`, import `signatures` from `app` and add this to the end of `delete_old`:

```python
    # An older notice is refused by its time, so its identifier has no more use.
    db.execute("DELETE FROM notices WHERE at < ?", (now - 2 * signatures.TOLERANCE,))
```

In `app/main.py`, import `CARRIER_KEYS` and call `keys(CARRIER_KEYS)` below `keys(FEED_KEYS)`. Now the older tests. They fail because they were written when anyone could be the carrier:

- In the table of `tests/test_access.py`, the row of `/webhooks/deliveries` becomes `{VISITOR: {401}, SUPPLIER: {401}, STAFF: {401}}`. No person is the carrier.
- In `tests/test_portal.py`, `test_the_carrier_changes_the_status`. In `tests/test_security.py`, `test_a_sent_order_does_not_change_its_price` and `test_the_notice_of_the_carrier_has_a_possible_number`. In each, add the parameter `carrier_notice`, and replace `json=NOTICE` with `**carrier_notice(NOTICE)`, where `NOTICE` is the dictionary that is already there.
- `test_a_delivery_never_goes_back`, which is in `tests/test_access.py` and perhaps also in `tests/test_security.py`, sends many notices, so each one needs its own identifier. Add `import secrets` to the file and use the beginning below.
- The two tests that build data of an earlier stage need `db.execute("DROP TABLE notices")` below the line of `DROP TABLE documents`.

```python
def test_a_delivery_never_goes_back(visitor, log_in, carrier_notice):
    def notice(order, status):
        new = carrier_notice({"order": order, "status": status}, secrets.token_hex(8))
        return visitor.post("/webhooks/deliveries", **new).status_code
```

Run the tests and `check.py notice-without-a-signature`. Then be the carrier. Create a key of practice, and put the same value, in the place of `KEY`, in two terminals. In Bash:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
export STOCKGATE_CARRIER_KEYS=KEY
```

In PowerShell, the second line is another one:

```powershell
$env:STOCKGATE_CARRIER_KEYS = "KEY"
```

Start the portal in one terminal, and in the other send these notices:

```bash
cd ../application-security-study-guide/practice/m07/signed-webhooks
python send_notice.py 1 sent --id notice-7
python send_notice.py 1 sent --id notice-7
python send_notice.py 1 delivered --minutes-ago 10
python send_notice.py 1 delivered --change
python send_notice.py 2 sent
```

## Expected results

With order 1 approved and order 2 open, as in the data of the portal:

```text
notice-7 200 {"status":"received"}
notice-7 200 {"status":"already received"}
notice-1941d196 401 {"detail":"Old or incomplete notice"}
notice-4fde22a1 401 {"detail":"Wrong signature"}
notice-c8e69813 409 {"detail":"This order cannot have this status now"}
```

The other identifiers are random. The last notice has a perfect signature, and the portal still says no: nobody approved order 2. The checker prints `0 problem(s)`.

## Common errors

Reading the JSON and writing it again before the HMAC: a space changes, and a good notice is refused. Checking the signature only when it is there: whoever sends none enters. Trusting the header `User-Agent` of the carrier: anyone writes it. A new identifier for each new try of the same notice: the portal does the work twice. "Old or incomplete notice" in every notice: compare the clocks of the two machines.

## Safety

The key of the practice stays in the history of your terminal, so use it only here. The program `send_notice.py` calls only `127.0.0.1`. A real library of Standard Webhooks expects a key that starts with `whsec_`, followed by random bytes in base64, and uses those bytes. Our portal uses the text of the key directly. To talk to such a library, the portal would first have to decode the key in that way.

## Guided activity

1. In `delivery`, save the result of `is_new` and call `db.commit()` just after it. Which test fails, and what would the carrier see in real life? Undo it.
2. The time may differ by five minutes, but the identifiers are kept for ten. Imagine a carrier with a clock four minutes ahead, and write the test that fails when `delete_old` uses only `signatures.TOLERANCE`. The clock `moving` is from M03.
3. The system of the carrier was invaded, and the attacker has the key. What can the attacker do in Stockgate, what can they not do, and what does Nortefrio do first?

Compare with the [answer](../answers/README.md#signed-webhooks).

## Summary

Calculate the HMAC over the raw body, with the identifier and the time. Refuse what is old, and do each notice once, in the same transaction as its change. Then apply the rules of the business, because a true sender can still be wrong.

## Navigation

[Guide](../../../README.md) · [Previous: A Safe Outgoing Client](../a-safe-outgoing-client/README.md) · [Next: Limits on Expensive Work](../limits-on-expensive-work/README.md)

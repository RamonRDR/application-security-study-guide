# Events Worth an Alert

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Record security events without secrets and raise an alert that someone will read

## Prerequisites

[Security Checks in the Pipeline](../security-checks-in-the-pipeline/README.md). Optional: [observability](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m06/observability/README.md) in the HTTP guide, about logs with a request ID.

## Concepts

Your portal refuses the attacks of the last seven modules, and tells nobody. Someone can try passwords all night, and in the morning there is only a line with `401`, without a name. This is the last planted flaw, `attack-without-a-trace`. There are two jobs here: write what happened, and make someone look.

**An event** answers when, what, who, from where and about which order. Record the logins, the changes of an account, the approvals and the refusals. Four rules:

- **Never the secret, not even the wrong one.** A wrong password is often the right one with one letter changed, or the password of another site.
- **Only a name that exists.** People type the password in the field of the name. The log says "a name that does not exist" and not what was typed.
- **One event, one line of JSON.** A visitor who sends a line break cannot invent a second event.
- **With an end.** Names and addresses are personal data. Ours stay for 90 days, because attacks are often noticed weeks later.

**An alert** is not an event. One wrong password is a normal morning. An alert is a small story, such as "many refusals and then a login that worked", and it says what to do first. An alert without an action, or one that rings every day, is soon ignored.

## Examples

The proof, in `tests/test_security.py`. The fixture `caplog` of pytest has the lines of the log:

```python
def test_a_refused_login_leaves_a_trace(visitor, caplog):
    visitor.post("/login", data={"name": "ana", "password": "river-lamp-43"})
    assert "login_refused" in caplog.text
    assert "river-lamp" not in caplog.text
```

Create `app/events.py`:

```python
"""The security log: what happened, when, from where and to whom. It never has a password, a code or a text of a form.

Each event is one line of JSON in `events/<day>.jsonl`, inside the data folder, and also in the common log.
"""
import json
import logging
import threading
from datetime import UTC, datetime, timedelta
from pathlib import Path

from fastapi import Request

from app import clock

KEEP_DAYS = 90
# These refusals have a name of their own. The others are `request_refused`, with the address and the status.
NAMES = {
    ("POST /login", 401): "login_refused",
    ("POST /login", 429): "login_blocked",
    ("GET /feed/orders", 401): "feed_refused",
    ("POST /webhooks/deliveries", 401): "notice_refused",
}
log = logging.getLogger("stockgate.events")
one_at_a_time = threading.Lock()


def record(request: Request, event: str, who: str | None = None, **facts: str | int) -> None:
    """Write one event. If it cannot be written, the request fails: an action without a trace is not accepted."""
    person = getattr(request.state, "person", None)
    line = json.dumps({
        "at": datetime.fromtimestamp(clock.now(), UTC).isoformat(),
        "event": event,
        "who": who or (person["name"] if person else None),
        "from": request.client.host if request.client else None,
        **facts})
    folder: Path = request.app.state.folder / "events"
    with one_at_a_time:
        folder.mkdir(exist_ok=True)
        with (folder / f"{day(0)}.jsonl").open("a", encoding="utf-8") as file:
            file.write(line + "\n")
    log.warning("%s", line)


def record_refusal(request: Request, status: int) -> None:
    """Every refusal of the portal passes here, so a new function has a trace without anyone remembering it."""
    route = getattr(request.scope.get("route"), "path", None)
    if route is None:
        # The address does not exist. Programs that visit every machine cause these all day.
        return
    address = f"{request.method} {route}"
    event = NAMES.get((address, status))
    known = getattr(request.state, "person", None) is not None
    if event is None and not (status in (403, 413, 429, 503) or status == 404 and known):
        return
    facts: dict[str, str | int] = {"address": address, "status": status}
    if "order_id" in request.path_params:
        # What the visitor typed there, but never longer than a number.
        facts["order"] = str(request.path_params["order_id"])[:20]
    record(request, event or "request_refused", getattr(request.state, "tried", None), **facts)


def day(ago: int) -> str:
    return (datetime.fromtimestamp(clock.now(), UTC) - timedelta(days=ago)).strftime("%Y-%m-%d")


def delete_old(folder: Path) -> None:
    """The log has names and addresses of people, so it also has an end."""
    for file in (folder / "events").glob("????-??-??.jsonl"):
        if file.stem < day(KEEP_DAYS):
            file.unlink()
```

Calling `record` before each `raise` would work until someone forgets one. All the refusals of the portal are an `HTTPException`, so one place sees them all. In `app/main.py`, add the imports, delete the mark of the flaw and put the handler inside `create_app`, after `only_this_machine`:

```python
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exception_handlers import http_exception_handler

from app.events import record, record_refusal


    @app.exception_handler(HTTPException)
    async def refusal(request: Request, error: HTTPException) -> Response:
        record_refusal(request, error.status_code)
        return await http_exception_handler(request, error)
```

In `only_this_machine`, add this line after the one that creates `reference`:

```python
            record(request, "internal_error", reference=reference)
```

In `app/access.py`, `login` now looks for the person first, to know which name may be written. Add the two imports and replace the function:

```python
from app.events import delete_old as delete_old_events
from app.events import record


@router.post("/login")
def login(request: Request, db: Database, name: Annotated[str, Form(max_length=100)],
          password: Annotated[str, Form(max_length=1000)], code: Annotated[str, Form(max_length=10)] = "") -> Response:
    person = db.execute("SELECT * FROM people WHERE name = ?", (name,)).fetchone()
    # People sometimes type the password in the field of the name, so the log only receives a name that exists.
    request.state.tried = person["name"] if person else "a name that does not exist"
    count_try(db, request, name)
    with PASSWORDS.one():
        right = check_password(password, person["password"] if person else None)
    # One answer for every mistake, so that nobody learns which part was right.
    if not right or person is None or (
            person["second_factor"] and not use_code(db, person["id"], person["second_factor"], code)):
        raise HTTPException(401, "Wrong name, password or code")
    if is_old(person["password"]):
        # Only now the portal knows the password, so this is the moment to store it in the new way.
        db.execute("UPDATE people SET password = ? WHERE id = ?", (hash_password(password), person["id"]))
    delete_old(db)
    delete_old_events(request.app.state.folder)
    record(request, "login_accepted", person["name"])
    forget_tries(db, request, name)
    response = go_to("/orders")
    sessions.start(db, request, response, person["id"])
    return response
```

The other actions need one line each. Where the function does not receive `request: Request` yet (`logout_everywhere`, `reset` and `approve`), add it as the first parameter. Add also `from app.events import record` in the other two files:

```python
# app/access.py
record(request, "sessions_ended")                      # logout_everywhere, after sessions.end_all
record(request, "reset_asked", person["name"])         # forgot, the first line inside the if
record(request, "password_changed", person["name"])    # reset, before the return
# app/second_factor.py
record(request, "second_factor_on")                    # turn_on, before the return
record(request, "second_factor_off")                   # turn_off, before the return
# app/orders.py
record(request, "price_approved", order=order_id, price=price)    # approve, before the return
```

Now the reader. `app/alerts.py` reads the file of one or more days. This is one of its four stories, and the function `close` gives the events of the same person in the last 10 minutes:

```python
    for name, group in close([event for event in events if event in refused or event["event"] == "login_accepted"], "who"):
        tries = sum(event in refused for event in group)
        if group[-1]["event"] == "login_accepted" and tries >= 4:
            found.append(f"{name} entered after {tries} refused logins. Ask {name} by another channel, and end the sessions")
```

The other three have the same form. Copy the file and the tests of the stage, and read them:

```bash
cp ../application-security-study-guide/stockgate/1.0/app/alerts.py app/
cp ../application-security-study-guide/stockgate/1.0/tests/test_events.py tests/
```

The portal now writes in a new folder, `events`, inside the folder of the data. If you have a test of M07 that lists every file there, as `test_a_name_is_never_a_path` does, it must ignore this folder. Add the line after the one that makes the list `files`:

```python
    files = [file for file in files if not file.startswith("events/")]
```

Run the tests and the checker, and then attack your own portal. In the browser, log in as Ana with a wrong password four times, and then with the right one. In another terminal, with the date of today in the name of the file (the date is in UTC):

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py attack-without-a-trace
python -m app.alerts data/events/2026-12-28.jsonl
```

## Expected results

Before the change, the checker says `attack-without-a-trace: the attack still works`. After it:

```text
1 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

The file has one line for each login. These are the last refusal and the login that worked, and then the answer of the alerts:

```text
{"at": "2026-12-28T19:42:59+00:00", "event": "login_refused", "who": "ana", "from": "127.0.0.1", "address": "POST /login", "status": 401}
{"at": "2026-12-28T19:43:00+00:00", "event": "login_accepted", "who": "ana", "from": "127.0.0.1"}

ALERT: ana entered after 4 refused logins. Ask ana by another channel, and end the sessions
1 alert(s)
```

## Common errors

Writing the event with `info`: the common configuration of Python shows only warnings, so the line never appears. Writing the name before knowing that it exists. Recording every page that opens: the important line disappears among thousands. An alert that says only "suspicious activity". Believing that the portal reads the alerts for you: `app.alerts` runs when someone runs it, so a real service needs a schedule and a person on duty.

## Safety

Attack only your own portal. The log is sensitive: it says who works when, and from where. Give it to few people. And who controls the machine can delete the log, so a real service sends a copy to another place, where the portal can add lines and not erase them.

## Guided activity

1. For each case, decide: no record, an event, or an event and an alert. Write the first action of each alert: (a) one wrong password; (b) Ana turns off the second factor; (c) a program asks for `/wp-login.php`, which does not exist; (d) three notices of delivery with a wrong signature in five minutes; (e) Carla approves a price; (f) someone logs in as Bruno after four refusals.
2. Try a wrong password for Bruno six times in your portal. Predict the events and the alerts, and then look. Do you agree with the rule?
3. An attacker who knows the 10 minutes tries one password every 11 minutes. Propose a story that sees this attacker, and say which normal person it would also accuse.

Compare with the [answer](../answers/README.md#events-worth-an-alert).

## Summary

Record who, what, when, from where and which order, in one place and without any secret. Turn a few stories into alerts, each one with a first action and a reader. A low threshold tires people, and a high one is quiet during the attack. Adjust it with real days.

## Navigation

[Guide](../../../README.md) · [Previous: Security Checks in the Pipeline](../security-checks-in-the-pipeline/README.md) · [Next: Receiving a Report](../receiving-a-report/README.md)

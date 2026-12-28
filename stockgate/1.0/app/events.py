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

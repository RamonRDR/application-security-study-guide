"""Read security logs and say what a person should look at now.

    python -m app.alerts data/events/2026-12-28.jsonl

Each rule is a story of an attack, and each alert says what to do first. It ends with 1 when there is an alert.
"""
import json
import sys
from collections.abc import Iterable, Iterator
from datetime import datetime
from pathlib import Path
from typing import Any

MINUTES = 10
Event = dict[str, Any]


def read(lines: Iterable[str]) -> list[Event]:
    return sorted((json.loads(line) for line in lines if line.strip()), key=lambda event: str(event["at"]))


def close(events: list[Event], key: str) -> Iterator[tuple[Any, list[Event]]]:
    """For each event, the ones with the same value of `key` in the minutes before it, and itself."""
    for number, last in enumerate(events):
        end = datetime.fromisoformat(last["at"])
        yield last[key], [event for event in events[:number + 1] if event[key] == last[key]
                          and (end - datetime.fromisoformat(event["at"])).total_seconds() <= MINUTES * 60]


def alerts(events: list[Event]) -> list[str]:
    refused = [event for event in events if event["event"] in ("login_refused", "login_blocked")]
    found = []
    for address, group in close(refused, "from"):
        names = {event["who"] for event in group}
        if len(group) >= 8 and len(names) >= 3:
            found.append(f"{address} tries the logins of {len(names)} people. Check if any login of this address was accepted")
    for name, group in close([event for event in events if event in refused or event["event"] == "login_accepted"], "who"):
        tries = sum(event in refused for event in group)
        if group[-1]["event"] == "login_accepted" and tries >= 4:
            found.append(f"{name} entered after {tries} refused logins. Ask {name} by another channel, and end the sessions")
    for name, group in close([event for event in events if event.get("status") == 404], "who"):
        if len({event.get("order") for event in group}) >= 5:
            found.append(f"{name} asks for orders that are not theirs. Look at what this session did today")
    for address, group in close([event for event in events if event["event"] in ("notice_refused", "feed_refused")], "from"):
        if len(group) >= 3:
            found.append(f"{address} sends requests with a wrong key. Ask the partner if something changed there")
    # The same story grows with each event, so only the last sentence of each beginning stays.
    return list({(text.split()[0], text.split(". ")[1]): text for text in found}.values())


def main(names: list[str]) -> int:
    found = alerts(read(line for name in names for line in Path(name).read_text(encoding="utf-8").splitlines()))
    for text in found:
        print("ALERT:", text)
    print(f"{len(found)} alert(s)")
    return int(bool(found))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

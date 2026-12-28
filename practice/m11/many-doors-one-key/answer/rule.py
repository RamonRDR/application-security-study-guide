"""Finds one password tried against many names, in the log of a login.

    python rule.py office.jsonl attack.jsonl

Each line of the log is {"at": "2026-12-28T08:00:00+00:00", "event": "refused", "who": "ana", "from": "192.0.2.10"}.
"""
import json
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

NAMES = 6
WINDOW = 30 * 60
MISTAKE = 10 * 60


def moment(event: dict) -> float:
    return datetime.fromisoformat(event["at"]).timestamp()


def without_success(events: list[dict]) -> list[dict]:
    """The refusals of people who did not enter from this address soon after. The others were typing mistakes."""
    entered = defaultdict(list)
    for event in events:
        if event["event"] == "accepted":
            entered[event["who"]].append(moment(event))
    return [event for event in events if event["event"] == "refused"
            and not any(0 <= time - moment(event) <= MISTAKE for time in entered[event["who"]])]


def busiest(refusals: list[dict]) -> tuple[set[str | None], float]:
    """The largest group of names in any window of 30 minutes, and when that window begins."""
    best: tuple[set[str | None], float] = (set(), 0)
    for first in refusals:
        start = moment(first)
        names = {event["who"] for event in refusals if 0 <= moment(event) - start <= WINDOW}
        if len(names) > len(best[0]):
            best = names, start
    return best


def find(events: list[dict]) -> list[dict]:
    """One alert for each address: {"address": ..., "names": [...], "entered": [...]}."""
    by_address = defaultdict(list)
    for event in sorted(events, key=moment):
        by_address[event["from"]].append(event)
    alerts = []
    for address, group in sorted(by_address.items()):
        names, start = busiest(without_success(group))
        if len(names) < NAMES:
            continue
        accepted = [event for event in group if event["event"] == "accepted"]
        before = {event["who"] for event in accepted if moment(event) < start}
        entered = {event["who"] for event in accepted if moment(event) >= start} - before
        alerts.append({"address": address, "names": sorted(name for name in names if name is not None), "entered": sorted(entered)})
    return alerts


def main(files: list[str]) -> int:
    for file in files:
        alerts = find([json.loads(line) for line in Path(file).read_text(encoding="utf-8").splitlines()])
        print(f"{file}: {len(alerts)} alert(s)")
        for alert in alerts:
            print(f"  {alert['address']} tried {len(alert['names'])} names. Look first at: {', '.join(alert['entered']) or 'nobody'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

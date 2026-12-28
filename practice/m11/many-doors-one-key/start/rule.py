"""Finds one password tried against many names, in the log of a login. This file has parts missing on purpose.

    python rule.py office.jsonl attack.jsonl

Each line of the log is {"at": "2026-12-28T08:00:00+00:00", "event": "refused", "who": "ana", "from": "192.0.2.10"}.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

NAMES = 6
WINDOW = 30 * 60
MISTAKE = 10 * 60


def find(events: list[dict]) -> list[dict]:
    """One alert for each address: {"address": ..., "names": [...], "entered": [...]}."""
    refused = defaultdict(set)
    for event in events:
        if event["event"] == "refused":
            refused[event["from"]].add(str(event["who"]))
    return [{"address": address, "names": sorted(names), "entered": []}
            for address, names in sorted(refused.items()) if len(names) >= NAMES]


def main(files: list[str]) -> int:
    for file in files:
        alerts = find([json.loads(line) for line in Path(file).read_text(encoding="utf-8").splitlines()])
        print(f"{file}: {len(alerts)} alert(s)")
        for alert in alerts:
            print(f"  {alert['address']} tried {len(alert['names'])} names. Look first at: {', '.join(alert['entered']) or 'nobody'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

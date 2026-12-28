"""Follow one value through security logs, in the order of time.

    python follow.py who bruno 2026-06-10.jsonl 2026-06-11.jsonl
    python follow.py from 203.0.113.50 2026-06-11.jsonl
"""
import json
import sys
from pathlib import Path


def follow(field, value, lines):
    events = [json.loads(line) for line in lines if line.strip()]
    return sorted((event for event in events if str(event.get(field)) == value), key=lambda event: event["at"])


def show(event):
    rest = ["%s=%s" % (name, event[name]) for name in event if name not in ("at", "event", "who", "from")]
    return "  ".join([event["at"][:19], event["event"].ljust(16), str(event["who"]), str(event["from"]), *rest])


def main(arguments):
    if len(arguments) < 3:
        print(__doc__)
        return 2
    field, value, *files = arguments
    found = follow(field, value, [line for name in files for line in Path(name).read_text(encoding="utf-8").splitlines()])
    for event in found:
        print(show(event))
    print("%d event(s)" % len(found))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

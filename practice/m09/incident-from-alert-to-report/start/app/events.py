"""The security log, one line of JSON for each event. This file belongs to an exercise that is wrong on purpose."""
import json
from pathlib import Path

from app.database import now


def record(folder: Path, event: str, account: str | None, member: str | None, address: str | None, **facts: str | int) -> None:
    line = {"at": now(), "event": event, "account": account, "member": member, "from": address, **facts}
    with (folder / "events.jsonl").open("a", encoding="utf-8") as file:
        file.write(json.dumps(line) + "\n")

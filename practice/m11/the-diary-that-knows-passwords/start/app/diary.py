"""The diary of the requests: one line of JSON for each one. This file has defects on purpose."""
import json
from pathlib import Path

from fastapi import Request


def write(folder: Path, request: Request, body: bytes, status: int, person: str | None) -> None:
    line = {
        "method": request.method,
        "url": str(request.url),
        "status": status,
        "person": person,
        "headers": dict(request.headers),
        "body": body.decode("utf-8", "replace"),
        "problems": getattr(request.state, "problems", []),
    }
    with (folder / "requests.jsonl").open("a", encoding="utf-8") as file:
        file.write(json.dumps(line, default=str) + "\n")

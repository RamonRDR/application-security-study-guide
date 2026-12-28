"""The diary of the requests: one line of JSON for each one. It chooses facts, and never copies what a visitor sent."""
import json
from pathlib import Path

from fastapi import Request


def write(folder: Path, request: Request, body: bytes, status: int, person: str | None) -> None:
    line = {
        "method": request.method,
        # The address as the code has it, "/invitations/{code}": the real one has the code, and maybe a query.
        "route": getattr(request.scope.get("route"), "path", None),
        "status": status,
        "person": person,
        "size": len(body),
        # Only the place of each problem. The error of Pydantic also has the value that was refused.
        "problems": [".".join(map(str, problem["loc"])) for problem in getattr(request.state, "problems", [])],
    }
    with (folder / "requests.jsonl").open("a", encoding="utf-8") as file:
        file.write(json.dumps(line) + "\n")

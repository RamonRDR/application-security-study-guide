"""The practice outbox: a file in the place of a mail service. It is ready. The exercise has parts missing on purpose."""
import json
from pathlib import Path

# What comes after # stays in the browser. It does not go to the server, to its log or to another site.
PAGE = "http://127.0.0.1:8010/reset#"


class Outbox:
    def __init__(self, folder: Path) -> None:
        self.file = folder / "outbox.jsonl"

    def send_link(self, name: str, token: str) -> None:
        self._write({"to": name, "kind": "reset", "link": PAGE + token})

    def send_warning(self, name: str) -> None:
        self._write({"to": name, "kind": "changed"})

    def _write(self, message: dict[str, str]) -> None:
        with self.file.open("a", encoding="utf-8") as file:
            file.write(json.dumps(message) + "\n")

"""What changes from one machine to another."""
import os
import secrets
from pathlib import Path

SHORTEST = 32


def token_key(folder: Path) -> bytes:
    """The key of the tokens: ROOMS_KEY, or one that this machine creates for itself. There is no key in the code."""
    given = os.environ.get("ROOMS_KEY")
    if given is not None:
        if len(given) < SHORTEST:
            raise ValueError("ROOMS_KEY needs %d characters or more" % SHORTEST)
        return given.encode()
    file = folder / "token.key"
    if not file.exists():
        file.write_bytes(secrets.token_hex(SHORTEST).encode())
    return file.read_bytes()

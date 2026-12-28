"""What changes from one machine to another: where the files are, and the secrets. No secret is in the code."""
import hashlib
import hmac
import os
from ipaddress import ip_address
from pathlib import Path
from urllib.parse import urlsplit

DATA = "STOCKGATE_DATA"
FEED_KEYS = "STOCKGATE_FEED_KEYS"
CARRIER_KEYS = "STOCKGATE_CARRIER_KEYS"
CARRIERS = "STOCKGATE_CARRIERS"
SHORTEST_KEY = 32


def data_folder() -> Path:
    folder = Path(os.environ.get(DATA, "data")).resolve()
    (folder / "documents").mkdir(parents=True, exist_ok=True)
    return folder


def keys(name: str) -> list[str]:
    """The keys of one variable, separated by commas. There are two only while one takes the place of the other."""
    found = [key.strip() for key in os.environ.get(name, "").split(",") if key.strip()]
    if any(len(key) < SHORTEST_KEY for key in found):
        # The message has the name of the variable, and never its value.
        raise RuntimeError(f"Each key of {name} needs at least {SHORTEST_KEY} characters")
    return found


def as_origin(address: str) -> str:
    """The scheme, the host and the port, always written in the same way: https://tracking.example:443"""
    parts = urlsplit(address)
    if parts.scheme not in ("http", "https") or not parts.hostname or parts.username is not None:
        raise ValueError("Not an address of the web")
    host = f"[{parts.hostname}]" if ":" in parts.hostname else parts.hostname
    return f"{parts.scheme}://{host}:{parts.port or {'http': 80, 'https': 443}[parts.scheme]}"


def carriers() -> set[str]:
    """The only places that the portal calls, separated by commas. Without this setting, it calls nobody."""
    found = {as_origin(text.strip()) for text in os.environ.get(CARRIERS, "").split(",") if text.strip()}
    for origin in found:
        if origin.startswith("http://") and not is_this_machine(urlsplit(origin).hostname or ""):
            raise RuntimeError(f"Each address of {CARRIERS} needs https. Only 127.0.0.1 may use http, for the practice")
    return found


def is_this_machine(host: str) -> bool:
    try:
        return ip_address(host).is_loopback
    except ValueError:
        return False


def is_one_of(sent: str, accepted: list[str]) -> bool:
    """Without a configured key, the answer is always no. The comparison looks at every key until its end."""
    digest = hashlib.sha256(sent.encode()).digest()
    return any([hmac.compare_digest(digest, hashlib.sha256(key.encode()).digest()) for key in accepted])

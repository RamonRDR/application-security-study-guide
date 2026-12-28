"""Which addresses of visitors become a link."""
from urllib.parse import urlsplit


def is_web_address(link: str) -> bool:
    """Say what is accepted, and not what is refused: the browser knows more ways to write an address than a list does."""
    if not link.isprintable() or " " in link:
        return False
    try:
        parts = urlsplit(link)
    except ValueError:
        return False
    return parts.scheme in ("http", "https") and bool(parts.hostname)

"""One solution: each text is escaped for the place where it appears."""
import json
from html import escape
from urllib.parse import urlsplit


def web_address(text: str) -> str:
    """Escaping does not change what an address does, so only two schemes are accepted."""
    return text if urlsplit(text).scheme in ("http", "https") else "#"


def script_value(text: str) -> str:
    """A JSON text, without the sign that could close the script."""
    return json.dumps(text).replace("<", "\\u003c")


def label(item: str, note: str, site: str, color: str) -> str:
    return f"""<!doctype html>
<h1>{escape(item)}</h1>
<input name="note" value="{escape(note)}">
<a href="{escape(web_address(site))}">Site of the supplier</a>
<script>const color = {script_value(color)};</script>
"""

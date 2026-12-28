"""Read the label as a browser does, and say where a text stopped being a text.

    python try_label.py          your label.py
    python try_label.py fixed    one solution
"""
import importlib
import json
import sys
from html.parser import HTMLParser

GOOD = {"item": "Boxes", "note": "fragile", "site": "https://serra-azul.example/", "color": "blue"}
TRIES = [
    ("item", "<b>Boxes</b>"),
    ("item", "Nuts & bolts < 5 mm"),
    ("note", "x onfocus=practice()"),
    ("note", 'x" onfocus="practice()'),
    ("site", "JavaScript:practice()"),
    ("site", '#" onclick="practice()'),
    ("color", '"; practice(); "'),
    ("color", "</script><b>blue</b>"),
    ("color", 'dark "sea" blue'),
]


class Reader(HTMLParser):
    """Collect the elements with the names of their attributes, and the four texts."""

    def __init__(self, page):
        super().__init__()
        self.shape, self.found, self.inside = [], {"item": "", "color": ""}, ""
        self.feed(page)
        self.close()

    def handle_starttag(self, tag, attributes):
        values = dict(attributes)
        self.shape.append((tag, sorted(values)))
        self.inside = tag
        if tag == "input":
            self.found["note"] = values.get("value")
        if tag == "a":
            self.found["site"] = values.get("href")

    def handle_endtag(self, tag):
        self.inside = ""

    def handle_data(self, data):
        if self.inside in ("h1", "script"):
            self.found["item" if self.inside == "h1" else "color"] += data


def value_of(script):
    """Return the text of `const color = "...";`, or None when the script is not that single line."""
    start, end = "const color = ", ";"
    try:
        return json.loads(script[len(start):-len(end)]) if script.startswith(start) and script.endswith(end) else None
    except ValueError:
        return None


def problem(label, field, text):
    """Return what went wrong, or None."""
    page = Reader(label(**{**GOOD, field: text}))
    if page.shape != Reader(label(**GOOD)).shape:
        return "the text created an element or an attribute"
    found = value_of(page.found["color"]) if field == "color" else page.found[field]
    if field == "site":
        return None if not found.lower().startswith("javascript:") else "the text is an address that runs"
    if found is None:
        return "the text became code of the script"
    return None if found == text else "the reader sees another text: " + found


def main():
    label = importlib.import_module(sys.argv[1] if len(sys.argv) > 1 else "label").label
    for field, text in TRIES:
        print(f"{field:6} {text:24} {problem(label, field, text) or 'ok'}")


if __name__ == "__main__":
    main()

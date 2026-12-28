"""One solution for the fifth rule: whole origins, compared as they are."""
from rules import PARTNER, allow

ALLOWED = {PARTNER}


def rule_e(origin):
    headers = {"Vary": "Origin"}
    if origin in ALLOWED:
        headers.update(allow(origin))
    return headers

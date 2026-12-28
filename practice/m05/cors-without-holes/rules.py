"""Four rules that real services use. Each one receives the header Origin and returns the headers of the answer."""

PARTNER = "https://app.nortefrio.example"


def allow(origin):
    return {"Access-Control-Allow-Origin": origin, "Access-Control-Allow-Credentials": "true"}


def rule_a(origin):
    return allow(origin) if origin else {}


def rule_b(origin):
    return allow(origin) if origin in (PARTNER, "null") else {}


def rule_c(origin):
    return allow(origin) if origin and origin.endswith("nortefrio.example") else {}


def rule_d(origin):
    return allow(origin) if origin and origin.startswith(PARTNER) else {}


def rule_e(origin):
    """Write the good rule here."""
    return {}

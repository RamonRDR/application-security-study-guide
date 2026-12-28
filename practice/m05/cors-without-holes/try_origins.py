"""Show which origins may read a private answer, by the rule that browsers follow for a request with cookies.

    python try_origins.py          the rules of rules.py
    python try_origins.py fixed    one solution for rule E
"""
import sys

import rules

ORIGINS = [
    "https://app.nortefrio.example",
    "https://other-site.example",
    "null",
    "https://evilnortefrio.example",
    "https://app.nortefrio.example.other-site.example",
    "http://app.nortefrio.example",
]


def may_read(headers, origin):
    """With cookies, the origin must be repeated exactly. The sign * is not enough."""
    return headers.get("Access-Control-Allow-Origin") == origin \
        and headers.get("Access-Control-Allow-Credentials") == "true"


def main():
    chosen = [rules.rule_a, rules.rule_b, rules.rule_c, rules.rule_d, rules.rule_e]
    if sys.argv[1:] == ["fixed"]:
        import fixed
        chosen[4] = fixed.rule_e
    print(f"{'origin of the page':50}", *"ABCDE", sep="  ")
    for origin in ORIGINS:
        marks = ["R" if may_read(rule(origin), origin) else "-" for rule in chosen]
        print(f"{origin:50}", *marks, sep="  ")


if __name__ == "__main__":
    main()

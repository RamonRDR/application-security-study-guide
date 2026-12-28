"""Give eight tokens to read_token: python try_tokens.py [module]"""
import importlib
import secrets
import sys

from validator import BadToken, make_token

KEY = secrets.token_bytes(32)
NOW = 1_800_000_000
GOOD = {"iss": "stockgate", "aud": "prices", "sub": "ana", "exp": NOW + 300}


def tokens():
    """Return each token with its description. Only the first one is good."""
    good = make_token(GOOD, KEY)
    changed = make_token({**GOOD, "sub": "carla"}, KEY)
    head, _body, signature = good.split(".")
    return {
        "good": good,
        "claims changed after signing": f"{head}.{changed.split('.')[1]}.{signature}",
        "algorithm none, no signature": make_token({**GOOD, "sub": "carla"}, KEY, "none"),
        "expired": make_token({**GOOD, "exp": NOW - 1}, KEY),
        "without exp": make_token({name: GOOD[name] for name in ("iss", "aud", "sub")}, KEY),
        "for another service": make_token({**GOOD, "aud": "newsletter"}, KEY),
        "from another issuer": make_token({**GOOD, "iss": "test-portal"}, KEY),
        "not a token": "hello",
    }


def result(read_token, token):
    try:
        return "accepted as " + read_token(token, KEY, NOW)["sub"]
    except BadToken as error:
        return f"refused: {error}"
    except Exception as error:
        return "internal error: " + type(error).__name__


if __name__ == "__main__":
    module = importlib.import_module(sys.argv[1] if len(sys.argv) > 1 else "validator")
    for description, token in tokens().items():
        print(f"{description:30}{result(module.read_token, token)}")

"""Signs the values of a link."""
import hashlib
import hmac
import json


def sign(key: bytes, kind: str, values: list[str | int]) -> str:
    # JSON marks where each value begins and ends, and writes a quote inside a value in another way.
    # So two different lists never give the same text. The kind is signed too: a gift is not an invitation.
    text = json.dumps([kind, *values])
    return hmac.new(key, text.encode(), hashlib.sha256).hexdigest()


def is_right(signature: str, key: bytes, kind: str, values: list[str | int]) -> bool:
    return hmac.compare_digest(sign(key, kind, values).encode(), signature.encode())

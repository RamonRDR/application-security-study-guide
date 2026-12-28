"""Signs the values of a link. This file has defects on purpose."""
import hashlib
import hmac


def sign(key: bytes, kind: str, values: list[str | int]) -> str:
    text = "".join(str(value) for value in values)
    return hmac.new(key, text.encode(), hashlib.sha256).hexdigest()


def is_right(signature: str, key: bytes, kind: str, values: list[str | int]) -> bool:
    return hmac.compare_digest(sign(key, kind, values).encode(), signature.encode())

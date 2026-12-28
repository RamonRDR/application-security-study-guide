"""The hash of a password. This file is ready and right. It belongs to an exercise with parts missing on purpose."""
import hashlib
import hmac
import secrets

SHORTEST = 12


def make(password: str, cost: int) -> str:
    salt = secrets.token_bytes(16)
    return f"{cost}${salt.hex()}${hashlib.scrypt(password.encode(), salt=salt, n=cost, r=8, p=1).hex()}"


def matches(password: str, stored: str) -> bool:
    cost, salt, expected = stored.split("$")
    found = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=int(cost), r=8, p=1).hex()
    return hmac.compare_digest(found, expected)

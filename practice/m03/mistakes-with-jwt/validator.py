"""A small reader of HS256 tokens, for study only. It lacks checks. Real code uses a maintained library."""
import base64
import hashlib
import hmac
import json


class BadToken(Exception):
    """The token must be refused."""


def encode(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def decode(text):
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def sign(text, key):
    return encode(hmac.digest(key, text.encode(), hashlib.sha256))


def make_token(claims, key, algorithm="HS256"):
    head = encode(json.dumps({"alg": algorithm, "typ": "JWT"}).encode())
    body = encode(json.dumps(claims).encode())
    signature = sign(f"{head}.{body}", key) if algorithm == "HS256" else ""
    return f"{head}.{body}.{signature}"


def read_token(token, key, now):
    """Return the claims of the token."""
    head, body, signature = token.split(".")
    header, claims = json.loads(decode(head)), json.loads(decode(body))
    if header["alg"] == "HS256" and signature != sign(f"{head}.{body}", key):
        raise BadToken("wrong signature")
    return claims

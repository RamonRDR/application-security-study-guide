"""One price list and three tools. Someone changes the list on the way: who notices?"""
import base64
import hashlib
import hmac
import secrets

LIST = b"Paper boxes: 12000"
CHANGED = b"Paper boxes: 99000"


def fingerprint(message):
    """A hash. Anyone can calculate it."""
    return hashlib.sha256(message).hexdigest()


def seal(message, key):
    """An HMAC. Only who has the key can calculate it."""
    return hmac.digest(key, message, "sha256").hex()


def same(sent, expected):
    return "accepted" if hmac.compare_digest(sent, expected) else "refused"


def main():
    encoded = base64.b64encode(LIST).decode()
    print("base64, on the way:           ", encoded)
    print("base64, read by anyone:       ", base64.b64decode(encoded).decode())

    print("hash, list changed:           ", same(fingerprint(LIST), fingerprint(CHANGED)))
    print("hash, list and hash changed:  ", same(fingerprint(CHANGED), fingerprint(CHANGED)))

    key, guess = secrets.token_bytes(32), secrets.token_bytes(32)
    print("HMAC, nothing changed:        ", same(seal(LIST, key), seal(LIST, key)))
    print("HMAC, list and seal changed:  ", same(seal(CHANGED, guess), seal(CHANGED, key)))


if __name__ == "__main__":
    main()

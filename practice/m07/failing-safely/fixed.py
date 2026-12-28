"""One solution. Read it after you have tried your own."""
import hashlib
import hmac


def signature_is_right(body, sent, key):
    if not key:
        return False
    return hmac.compare_digest(hmac.new(key, body, hashlib.sha256).hexdigest(), sent)


def is_blocked(name, read_blocked):
    """An error goes up, and the login ends without a session."""
    return name in read_blocked()


def may_approve(role, price, limits):
    """A role without a limit may approve nothing."""
    return role in limits and price <= limits[role]


def is_recent(sent_at, now):
    try:
        return abs(now - int(sent_at)) <= 300
    except ValueError:
        return False


def needs_second_factor(setting):
    if setting not in ("on", "off"):
        raise ValueError("the second factor must be on or off")
    return setting == "on"


def message_of_the_day(read_message):
    """This one protects nothing, so the page may live without it."""
    try:
        return read_message()
    except OSError:
        return ""

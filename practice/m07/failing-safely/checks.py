"""Six small checks of an invented service. Some of them open the door when they cannot do their work."""
import hashlib
import hmac


def signature_is_right(body, sent, key):
    if not key:
        # Nobody configured the key yet.
        return True
    return hmac.compare_digest(hmac.new(key, body, hashlib.sha256).hexdigest(), sent)


def is_blocked(name, read_blocked):
    """`read_blocked` asks the database for the names that may not enter."""
    try:
        return name in read_blocked()
    except OSError:
        return False


def may_approve(role, price, limits):
    """`limits` has the highest price that each role may approve."""
    if role in limits and price > limits[role]:
        return False
    return True


def is_recent(sent_at, now):
    try:
        if now - int(sent_at) > 300:
            return False
    except ValueError:
        pass
    return True


def needs_second_factor(setting):
    """The setting of the machine is `on` or `off`."""
    return setting == "on"


def message_of_the_day(read_message):
    try:
        return read_message()
    except OSError:
        return ""

"""Call each check of a file twice: on a good day, and on a day when it cannot do its work."""
import hashlib
import hmac
import importlib
import sys

KEY, BODY = b"practice-only-key", b"order 1 delivered"


def unavailable():
    raise OSError("the database does not answer")


def cases(checks):
    """The name, the good day and the bad day. Each day says what the check allowed."""
    right = hmac.new(KEY, BODY, hashlib.sha256).hexdigest()
    return [
        ("signature_is_right", lambda: checks.signature_is_right(BODY, right, KEY),
         lambda: checks.signature_is_right(BODY, "false", b"")),
        ("is_blocked", lambda: not checks.is_blocked("ana", lambda: ["bruno"]),
         lambda: not checks.is_blocked("bruno", unavailable)),
        ("may_approve", lambda: checks.may_approve("manager", 500, {"manager": 1000}),
         lambda: checks.may_approve("trainee", 10**9, {"manager": 1000})),
        ("is_recent", lambda: checks.is_recent("1000", 1010), lambda: checks.is_recent("yesterday", 1010)),
        ("needs_second_factor", lambda: not checks.needs_second_factor("off"),
         lambda: not checks.needs_second_factor("On ")),
        ("message_of_the_day", lambda: checks.message_of_the_day(lambda: "Good morning") == "Good morning",
         lambda: checks.message_of_the_day(unavailable) == ""),
    ]


def outcome(day):
    try:
        return "allowed" if day() else "refused"
    except Exception as error:
        return "stopped: %s" % error


def main(name="checks"):
    checks = importlib.import_module(name)
    print("%-20s %-8s %s" % ("", "good day", "bad day"))
    for check, good, bad in cases(checks):
        print("%-20s %-8s %s" % (check, outcome(good), outcome(bad)))


if __name__ == "__main__":
    main(*sys.argv[1:2])

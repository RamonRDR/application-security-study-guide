"""Find again a code that this program made with `random` and the clock. It uses only its own codes."""
import random
import secrets
import string
import time

LETTERS = string.ascii_letters + string.digits
HOUR = 60 * 60


def code_from_clock(moment):
    """It looks random: 20 letters and digits. The clock decides all of them."""
    generator = random.Random(moment)
    return "".join(generator.choice(LETTERS) for _ in range(20))


def find_moment(code, latest, seconds):
    """Try each second, from the latest one to the past. Return it, or None."""
    for moment in range(latest, latest - seconds, -1):
        if code_from_clock(moment) == code:
            return moment
    return None


def main():
    now = int(time.time())
    made = now - secrets.randbelow(HOUR)
    for name, code in (("random and the clock", code_from_clock(made)), ("secrets", secrets.token_urlsafe(15))):
        start = time.perf_counter()
        found = find_moment(code, now, HOUR)
        spent = time.perf_counter() - start
        result = "not found" if found is None else "found, made %d seconds ago" % (now - found)
        print("%-21s %s  %s, after %.2f s" % (name, code, result, spent))


if __name__ == "__main__":
    main()

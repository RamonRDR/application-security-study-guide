"""The rule for a new password, and how the portal stores it: slow to try, and different for each person."""
import hashlib
import hmac
import secrets

SHORTEST, LONGEST = 15, 128
# A small sample for the practice. A real service compares with a list of leaked passwords.
COMMON = {"passwordpassword", "password12345678", "123456789012345", "1234567890123456", "qwertyuiopasdfgh",
          "aaaaaaaaaaaaaaa", "letmeinletmein1", "iloveyouiloveyou"}


def problem_with(password: str, name: str) -> str | None:
    """Return what is wrong with the password, or None. It asks for no symbol, number or capital letter."""
    if len(password) < SHORTEST:
        return f"The password needs at least {SHORTEST} characters. A sentence works well"
    if len(password) > LONGEST:
        return f"The password has more than {LONGEST} characters"
    simple = password.casefold()
    if simple in COMMON or len(set(simple)) < 4:
        return "This password is one of the first that an attacker tries"
    if simple.replace(name.casefold(), "").replace("stockgate", "").strip(" -_.0123456789") == "":
        return "This password has only your name, the name of the portal and numbers"
    return None


# 2**COST rounds of 8 blocks, 5 times: 16 MB of memory and some tenths of a second for each try.
COST, BLOCKS, TIMES = 14, 8, 5


def scrypt(text: str, salt: str, cost: int, blocks: int, times: int) -> str:
    return hashlib.scrypt(text.encode(), salt=bytes.fromhex(salt), n=2**cost, r=blocks, p=times,
                          maxmem=256 * blocks * 2**cost, dklen=32).hex()


def hash_password(password: str, kind: str = "scrypt") -> str:
    """The numbers stay with the hash, so that they can grow later without losing the old ones."""
    salt = secrets.token_hex(16)
    return f"{kind}${COST}${BLOCKS}${TIMES}${salt}${scrypt(password, salt, COST, BLOCKS, TIMES)}"


def wrap_old_hash(old: str) -> str:
    """Protect a SHA-256 of an earlier stage today, without knowing the password."""
    return hash_password(old, "scrypt-of-sha256")


def check_password(password: str, stored: str | None) -> bool:
    """Without a stored password the work is the same, so the time does not tell which names exist."""
    kind, cost, blocks, times, salt, expected = (stored or NOBODY).split("$")
    text = hashlib.sha256(password.encode()).hexdigest() if kind == "scrypt-of-sha256" else password
    same = hmac.compare_digest(scrypt(text, salt, int(cost), int(blocks), int(times)), expected)
    return same and stored is not None


def is_old(stored: str) -> bool:
    return not stored.startswith(f"scrypt${COST}${BLOCKS}${TIMES}$")


# Nobody has this password.
NOBODY = hash_password(secrets.token_hex(16))

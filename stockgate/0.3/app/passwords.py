"""The rule for a new password: long, and not one that everybody tries first."""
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

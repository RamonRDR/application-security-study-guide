# Passwords People Can Use

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Write a password rule based on length and known leaks, not on symbols

## Prerequisites

[Limiting Password Guesses](../limiting-password-guesses/README.md).

## Concepts

"At least 8 characters, with a capital letter, a number and a symbol, changed every 90 days." Most people answer this rule in the same way: `Password1!`, and three months later `Password2!`. The rule is satisfied, and the attacker knows the trick. The person is annoyed and gains nothing.

The current recommendation of NIST, the standards institute of the United States, is in [SP 800-63B-4](https://pages.nist.gov/800-63-4/sp800-63b/authenticators). For a service, the main points are:

- At least 15 characters when the password is the only proof, and at least 8 when there is always a second factor.
- No rule about capital letters, numbers or symbols.
- No change by calendar. Ask for a new password when there is evidence that it was exposed.
- Compare the whole new password with a list of common and leaked ones.
- Accept long passwords, up to 64 characters or more, and let password managers fill the field.

Where does the list come from? The service Have I Been Pwned lets a program ask about a leaked password without sending it. The program calculates the SHA-1 of the password and sends only the first 5 characters. The [answer](https://haveibeenpwned.com/API/v3) has the rest of every known hash that starts like that, and the program looks for its own at home. The service learns a group of many passwords, and not which one you asked about. This idea is called k-anonymity.

Stockgate does not call it, because the practice does not leave your machine. It has a tiny list, only to show the place of the check.

## Examples

The only place where a person chooses a password is the reset. Add the proof to `tests/test_security.py`:

```python
def test_a_reset_refuses_a_short_password(visitor, log_in):
    ana = log_in("ana")
    visitor.post("/forgot", data={"name": "ana"})
    code = ana.get("/mail").text.split("Your reset code is ")[1].split("<")[0]
    assert visitor.post("/reset", data={"code": code, "password": "Ab1!"}).status_code == 422
    assert visitor.post("/reset", data={"code": code, "password": "blue pallets sing"}).status_code == 200
```

Create `app/passwords.py`:

```python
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
```

In `app/access.py`, import it and replace the function `reset`:

```python
from app.passwords import problem_with


@router.post("/reset")
def reset(db: Database, code: Annotated[str, Form()], password: Annotated[str, Form()]) -> Response:
    found = db.execute("SELECT person FROM reset_codes WHERE code = ?", (code,)).fetchone()
    if found is None:
        raise HTTPException(400, "Unknown code")
    person = db.execute("SELECT * FROM people WHERE id = ?", (found["person"],)).fetchone()
    problem = problem_with(password, person["name"])
    if problem is not None:
        raise HTTPException(422, problem)
    db.execute("UPDATE people SET password = ? WHERE id = ?", (hash_password(password), person["id"]))
    db.execute("DELETE FROM reset_codes WHERE person = ?", (person["id"],))
    return go_to("/login")
```

An old test now breaks for a good reason: `test_password_reset`, in `tests/test_portal.py`, uses `a new password`, with 14 characters. Change it to `a much longer password` in the two places. The rule changed, so the test changes with it.

## Expected results

Before the fix, the portal accepts four characters, with their capital letter, number and symbol:

```text
E       AssertionError: assert 200 == 422
```

After it, all the tests pass. To see the idea of the 5 characters without the network, run this with a password that everybody knows:

```bash
python -c "import hashlib; h = hashlib.sha1(b'password').hexdigest().upper(); print(h[:5], h[5:])"
```

```text
5BAA6 1E4C9B93F3F0682250B6CF8331B7EE68FD8
```

A program would send `5BAA6` and look for the second part in the answer.

## Common errors

Adding "just one symbol" to the rule: you are back at `Password1!`. Refusing spaces: a sentence is easy to remember, and it has them. Cutting a long password without a warning: the person believes in a password that is not the one stored. Reading SHA-1 here as a way to store passwords: it is only an index to search a public list. Module M06 fixes how the portal stores them.

## Safety

Do not test your real passwords with the commands of this lesson: a terminal keeps a history. And never write a refused password in the log, because it is often the right password of another site.

## Guided activity

1. Say which of these passwords the portal accepts for Ana, and why: `Tr0ub4dor&3`, `a rainy day in may`, `Password12345678`, `abababababababab`, `ana-stockgate-2026`, `stockgate password`. Then create `try_passwords.py` in `my-stockgate` and check:

```python
from app.passwords import problem_with

for password in ("Tr0ub4dor&3", "a rainy day in may", "Password12345678",
                 "abababababababab", "ana-stockgate-2026", "stockgate password"):
    print(password, "|", problem_with(password, "ana"))
```

2. One of the accepted ones is a bad password. Which one? What would catch it in a real service?
3. Rewrite this policy, and give the reason for each change: "From 8 to 16 characters, with a symbol. Change it every 90 days. For your safety, pasting is blocked."

Compare with the [answer](../answers/README.md#passwords-people-can-use).

## Summary

Ask for length, refuse the passwords that attackers already know, and leave the rest to the person. Do not ask for symbols and do not force a change without a reason. A rule that people can follow is part of the defense.

## Navigation

[Guide](../../../README.md) · [Previous: Limiting Password Guesses](../limiting-password-guesses/README.md) · [Next: Session Identifiers](../session-identifiers/README.md)

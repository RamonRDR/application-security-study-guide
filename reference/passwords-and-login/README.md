# Passwords and Login

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

How to store a password, slow down guesses, recover an account and ask for a second factor.

## hashlib.scrypt

Calculates a password hash that is slow and uses memory on purpose, so that each guess on a stolen database costs time.

**Form**

```python
hashlib.scrypt(password, salt=salt, n=cost, r=blocks, p=times, maxmem=limit, dklen=length)
```

**Example**

```python
# 2**COST rounds of 8 blocks, 5 times: 16 MB of memory and some tenths of a second for each try.
COST, BLOCKS, TIMES = 14, 8, 5


def scrypt(text: str, salt: str, cost: int, blocks: int, times: int) -> str:
    return hashlib.scrypt(text.encode(), salt=bytes.fromhex(salt), n=2**cost, r=blocks, p=times,
                          maxmem=256 * blocks * 2**cost, dklen=32).hex()
```

**Caution:** Use a new random salt for each password, and keep the numbers with the hash. SHA-256 alone is fast, so it is wrong here even with a salt.

**Learn:** [Upgrading Stored Passwords](../../modules/m06/upgrading-stored-passwords/README.md) · [Documentation](https://docs.python.org/3/library/hashlib.html)

## Password Hash Upgrade

Moves old fast hashes to a slow one without asking for new passwords: wrap all of them today, and store the direct form at the next login.

**Form**

```text
today:            slow_hash(old_hash), for everyone
at the next login: slow_hash(password), for the person who entered
```

**Example**

```python
if is_old(person["password"]):
    # Only now the portal knows the password, so this is the moment to store it in the new way.
    db.execute("UPDATE people SET password = ? WHERE id = ?", (hash_password(password), person["id"]))
```

**Caution:** Wrap everyone in one transaction. If the upgrade stops in the middle and runs again, some hashes are wrapped twice and the right password is refused.

**Learn:** [Upgrading Stored Passwords](../../modules/m06/upgrading-stored-passwords/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)

## Password Length Rule

Asks for length and not for symbols, because a long sentence is easier to remember and harder to guess.

**Form**

```text
at least 15 characters when the password is the only factor
accept at least 64, with spaces
no rule about symbols, and no change without a reason
```

**Example**

```python
SHORTEST, LONGEST = 15, 128
if len(password) < SHORTEST:
    problem = f"The password needs at least {SHORTEST} characters. A sentence works well"
```

**Caution:** Apply the rule when a password is created or changed. At the login, accept the older ones, or people with a short password stay outside.

**Learn:** [Passwords People Can Use](../../modules/m03/passwords-people-can-use/README.md) · [Documentation](https://pages.nist.gov/800-63-4/sp800-63b.html)

## Common Password Blocklist

Refuses the passwords that attackers try first, because length alone accepts `passwordpassword`.

**Form**

```python
if password.casefold() in COMMON:
    problem = "a sentence that says why, so that the person can choose another"
```

**Example**

```python
simple = password.casefold()
if simple in COMMON or len(set(simple)) < 4:
    problem = "This password is one of the first that an attacker tries"
```

**Caution:** Compare the whole password, and not parts of it. The list of Stockgate is a small sample: a real service uses a list of leaked passwords.

**Learn:** [Passwords People Can Use](../../modules/m03/passwords-people-can-use/README.md) · [Documentation](https://pages.nist.gov/800-63-4/sp800-63b.html)

## Login Attempt Limit

Counts the tries for a name and an address, and answers 429 with the time to wait when there were too many.

**Form**

```http
HTTP/1.1 429 Too Many Requests
Retry-After: seconds
```

**Example**

```python
if total > TRIES:
    db.rollback()
    wait = first + WINDOW - clock.now()
    raise HTTPException(429, "Too many tries. Wait and try again", {"Retry-After": str(wait)})
```

**Caution:** Count before you check the password, or many requests at once pass together. A count only by name lets a stranger lock the owner out, and this one does not stop many machines.

**Learn:** [Limiting Password Guesses](../../modules/m03/limiting-password-guesses/README.md) · [Documentation](https://datatracker.ietf.org/doc/html/rfc6585)

## Same Answer for Every Login Mistake

Hides which names exist, in the text of the answer and in the time that it takes.

**Form**

```text
wrong name, wrong password or wrong code: the same status, the same text and the same work
```

**Example**

```python
def check_password(password: str, stored: str | None) -> bool:
    """Without a stored password the work is the same, so the time does not tell which names exist."""
    kind, cost, blocks, times, salt, expected = (stored or NOBODY).split("$")
    text = hashlib.sha256(password.encode()).hexdigest() if kind == "scrypt-of-sha256" else password
    same = hmac.compare_digest(scrypt(text, salt, int(cost), int(blocks), int(times)), expected)
    return same and stored is not None
```

**Caution:** The password reset and the page that creates an account can tell the same secret. Give them one answer too.

**Learn:** [A Second Factor](../../modules/m03/a-second-factor/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)

## Password Reset Code

Lets a person enter without the old password, so it needs the care of a login: random, short in time and used once.

**Form**

```python
code = secrets.token_urlsafe(32)
```

**Example**

```python
# Deleting and reading in one command: two requests at the same time cannot use the same code.
found = db.execute("DELETE FROM reset_codes WHERE code = ? AND expires > ? RETURNING person",
                   (sessions.hash_token(code), clock.now())).fetchone()
```

**Caution:** Store only the hash of the code. At the end, close every session of the person and send a message about the change.

**Learn:** [Safe Password Reset](../../modules/m03/safe-password-reset/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html)

## TOTP Code

Asks for six digits that change every 30 seconds, so that a stolen password is not enough.

**Form**

```text
code = six digits of HMAC(secret, time in seconds // 30)
```

**Example**

```python
changed = db.execute("UPDATE people SET last_step = ? WHERE id = ? AND last_step < ?", (step, person, step))
```

**Caution:** Each code works once, and the tries have a limit. It does not stop a false page that sends the code at once to the real one.

**Learn:** [A Second Factor](../../modules/m03/a-second-factor/README.md) · [Documentation](https://datatracker.ietf.org/doc/html/rfc6238)

---

[Guide](../../README.md) · [Reference](../README.md) · [Previous: Injection Defenses](../injection-defenses/README.md) · [Next: Sessions and Tokens](../sessions-and-tokens/README.md)

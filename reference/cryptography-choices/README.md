# Cryptography Choices

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Which tool answers each question, from a hash to a certificate, and how to keep and change its key.

## Cryptographic Hash

Answers "is this the same content?" with a short fingerprint that anyone can calculate. SHA-256 is a common choice.

**Form**

```python
hashlib.sha256(content).hexdigest()
```

**Example**

```python
def fingerprint(message):
    """A hash. Anyone can calculate it."""
    return hashlib.sha256(message).hexdigest()
```

**Caution:** It does not say who made the content. An attacker who changes the message calculates the hash again. It is also too fast for passwords.

**Learn:** [Hash, Signature or Encryption](../../modules/m06/choosing-the-right-tool/README.md) · [Documentation](https://csrc.nist.gov/pubs/fips/180-4/upd1/final)

## HMAC

Answers "did this come from someone who has our key, without a change?". Both sides have the same key.

**Form**

```python
hmac.digest(key, message, "sha256")
```

**Example**

```python
def seal(message, key):
    """An HMAC. Only who has the key can calculate it."""
    return hmac.digest(key, message, "sha256").hex()
```

**Caution:** Do not join the key and the message in a common hash. And whoever can check an HMAC can also make one, so it does not prove which side made it.

**Learn:** [Hash, Signature or Encryption](../../modules/m06/choosing-the-right-tool/README.md) · [Documentation](https://docs.python.org/3/library/hmac.html)

## Digital Signature

Answers "who made this?" for people who must not be able to make it. The private key signs, and the public key checks.

**Form**

```text
private key, only with the author: sign(message)
public key, with everyone:         verify(signature, message)
```

**Example**

```python
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

private_key = Ed25519PrivateKey.generate()
signature = private_key.sign(b"Paper boxes: 12000")
private_key.public_key().verify(signature, b"Paper boxes: 12000")  # raises InvalidSignature when it is wrong
```

**Caution:** The public key must arrive by a way that you trust, or you check the signature of the attacker. Python alone does not sign: the package `cryptography`, which Stockgate does not use, does.

**Learn:** [Hash, Signature or Encryption](../../modules/m06/choosing-the-right-tool/README.md) · [Documentation](https://cryptography.io/en/latest/hazmat/primitives/asymmetric/ed25519/)

## Fernet

Encrypts a text with a key, so that only who has the key reads it, and notices when someone changed it. It is part of the package `cryptography`.

**Form**

```python
token = Fernet(key).encrypt(content)
content = Fernet(key).decrypt(token)
```

**Example**

```python
from cryptography.fernet import Fernet

key = Fernet.generate_key()  # it lives outside the database that has the token
token = Fernet(key).encrypt(b"account of Serra Azul")
assert Fernet(key).decrypt(token) == b"account of Serra Azul"
```

**Caution:** A key beside the data protects nothing: whoever copies one copies both. If the key is lost, nobody opens the data again. Do not encrypt passwords: use a slow hash.

**Learn:** [Hash, Signature or Encryption](../../modules/m06/choosing-the-right-tool/README.md) · [Documentation](https://cryptography.io/en/latest/fernet/)

## secrets Module

Makes random values that nobody can predict, for a session, a code or a key.

**Form**

```python
secrets.token_urlsafe(32)
secrets.token_hex(16)
secrets.choice(options)
```

**Example**

```python
code = secrets.token_urlsafe(32)
```

**Caution:** Do not use `random`, the clock or a UUID to open a door. Count how many values were possible, and do not look at how strange the text seems.

**Learn:** [Numbers Nobody Can Guess](../../modules/m06/numbers-nobody-can-guess/README.md) · [Documentation](https://docs.python.org/3/library/secrets.html)

## hmac.compare_digest

Compares two secrets without stopping at the first different letter, so that the time does not say how much of a guess was right.

**Form**

```python
hmac.compare_digest(sent_bytes, expected_bytes)
```

**Example**

```python
def is_one_of(sent: str, accepted: list[str]) -> bool:
    """Without a configured key, the answer is always no. The comparison looks at every key until its end."""
    digest = hashlib.sha256(sent.encode()).digest()
    return any([hmac.compare_digest(digest, hashlib.sha256(key.encode()).digest()) for key in accepted])
```

**Caution:** With texts it accepts only ASCII, and a letter such as `ñ` sent by a visitor raises an error. Turn both sides into bytes first.

**Learn:** [Changing a Key in Use](../../modules/m06/changing-a-key-in-use/README.md) · [Documentation](https://docs.python.org/3/library/hmac.html)

## ssl.create_default_context

Prepares a client that checks who signed the certificate of the other side, its dates and its name, before it sends anything.

**Form**

```python
context = ssl.create_default_context()
context.load_verify_locations("authority-of-the-company.pem")
```

**Example**

```python
connection.sock = ssl.create_default_context().wrap_socket(plain, server_hostname=host)
```

**Caution:** `verify=False` and `CERT_NONE` keep the encryption and accept anyone, including an attacker in the middle. When a good server is refused, add its authority to that client.

**Learn:** [Checking the Other Side](../../modules/m06/checking-the-other-side/README.md) · [Documentation](https://docs.python.org/3/library/ssl.html)

## Secret Outside the Code

Reads a key from the settings of the machine, so that a copy of the code opens nothing and the key can change without a new version.

**Form**

```python
key = os.environ.get("NAME_OF_THE_SETTING", "")
```

**Example**

```python
found = [key.strip() for key in os.environ.get(name, "").split(",") if key.strip()]
if any(len(key) < SHORTEST_KEY for key in found):
    # The message has the name of the variable, and never its value.
    raise RuntimeError(f"Each key of {name} needs at least {SHORTEST_KEY} characters")
```

**Caution:** Without the setting, refuse everyone: a default key is a key in the code again. A variable can still be read by other programs of the same person, so a real service often uses a service of secrets.

**Learn:** [Changing a Key in Use](../../modules/m06/changing-a-key-in-use/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

## Key Rotation

Replaces a key without refusing a valid request: the side that checks accepts two keys while the other side changes.

**Form**

```text
1. the side that checks accepts the old and the new
2. the side that sends changes to the new
3. the side that checks forgets the old
```

**Example**

```text
STOCKGATE_FEED_KEYS = old key,new key    while the accounting system changes
STOCKGATE_FEED_KEYS = new key            the end of the change
```

**Caution:** The change ends only when the old key stops working. If a stranger has it, remove it at once and accept that some valid requests are refused.

**Learn:** [Changing a Key in Use](../../modules/m06/changing-a-key-in-use/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Key_Management_Cheat_Sheet.html)

---

[Guide](../../README.md) · [Reference](../README.md) · [Previous: Security Headers](../security-headers/README.md) · [Next: Files and Outgoing Requests](../files-and-outgoing-requests/README.md)

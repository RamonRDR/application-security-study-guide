# Hash, Signature or Encryption

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Choose between hash, signature and encryption by the question to be answered

## Prerequisites

[Headers with a Reason](../../m05/headers-with-a-reason/README.md) and your folder `my-stockgate`, with the fixes of M05.

## Concepts

"We encrypt the passwords with SHA-256." "The key is safe, it is in base64." Both sentences appear in real projects, and both name the wrong tool. Start from the question that you need to answer, and the tool follows:

| Question | Tool | Who can do it | Can it be undone? |
|---|---|---|---|
| Did it change by accident? | Hash, such as SHA-256 | Anyone | No |
| Did it come from someone who has our key? | HMAC | Who has the key | No |
| Who made it, for people who must not be able to make it? | Signature | The owner of the private key. Everyone can check | No |
| Who may read it? | Encryption | Who has the key | Yes, with the key |
| Is this the right password? | Slow hash with a salt | Anyone, slowly | No |

Base64 is not in the table. It only writes bytes with common letters, and anyone reads it back. It protects nothing.

You already use two of these tools. The portal keeps the SHA-256 of each session identifier, the hidden field of the forms is an HMAC, and the codes of the phone are an HMAC of the time.

Never invent your own algorithm, and do not join the pieces of a known one by hand. A mistake there does not cause an error: everything seems to work. Python brings hashes and HMAC, and does not bring encryption. For that, use a maintained library, such as [Fernet, of cryptography](https://cryptography.io/fernet.html), which hides the text and also notices a change.

## Examples

Nortefrio sends a list of prices, and someone changes it on the way. Read `practice/m06/choosing-the-right-tool/three_tools.py`. These are its two important functions:

```python
def fingerprint(message):
    """A hash. Anyone can calculate it."""
    return hashlib.sha256(message).hexdigest()


def seal(message, key):
    """An HMAC. Only who has the key can calculate it."""
    return hmac.digest(key, message, "sha256").hex()
```

Run it from `my-stockgate`:

```bash
python ../application-security-study-guide/practice/m06/choosing-the-right-tool/three_tools.py
```

## Expected results

```text
base64, on the way:            UGFwZXIgYm94ZXM6IDEyMDAw
base64, read by anyone:        Paper boxes: 12000
hash, list changed:            refused
hash, list and hash changed:   accepted
HMAC, nothing changed:         accepted
HMAC, list and seal changed:   refused
```

Look at the fourth line. A hash sent together with the message does not stop an attacker, who changes the message and calculates the hash again. In the last line, the attacker has to guess the key, and the seal is refused. The commands of this module were run on Linux.

## Common errors

Encrypting passwords: whoever takes the key reads all of them, and the portal never needs to read one. Hiding a phone behind a hash: the possible phones are few, and a program tries them all. Joining the key and the message in a common SHA-256: use HMAC, which was made for this. Believing that encryption proves who sent a text: some forms do not notice a change.

## Safety

The key of the example is created in each run and disappears. Never paste a real key or a real password in a site that "decodes" or "calculates" for you: from then on, someone else has it.

## Guided activity

1. Choose the tool for each case, and write the question that it answers: (a) check that a backup was copied without damage; (b) the carrier must prove that a notice of delivery is its own; (c) keep the bank account of a supplier, which the staff has to read; (d) publish a program that thousands of people will check; (e) keep a code of reset with 256 random bits; (f) keep a password.
2. In `people`, the column `second_factor` has the secret of the phone as a plain text. Why can the portal not store only its hash? A colleague proposes to encrypt it with a key written in the same database. Say what changes for someone who copies the file, and propose a better place for the key.
3. With your better place, name two attacks that still read the secret.

Compare with the [answer](../answers/README.md#hash-signature-or-encryption).

## Summary

Ask first: did it change, who made it, who may read it, or is it the right password? Hash, HMAC or signature, encryption and slow hash answer them in this order. Base64 answers none. Use a known tool, and decide where its key lives.

## Navigation

[Guide](../../../README.md) · [Next: Upgrading Stored Passwords](../upgrading-stored-passwords/README.md)

# Common Mistakes with JWT

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Find the checks missing from a token validation and decide when a session is the better choice

## Prerequisites

[A Second Factor](../a-second-factor/README.md). For a review of the parts of a token, see [JWT](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m05/jwt/README.md).

## Concepts

The session of Stockgate is a random value, and all the facts stay in the database. A JWT does the opposite: the facts, called claims, travel in the token, and a signature proves who wrote them. A service can check it without asking anyone. That is its advantage, and also the source of its mistakes: every check that the service forgets is a check that nobody makes.

Imagine that Nortefrio creates a small service of prices. The portal signs a token for each person, and the service must ask five questions:

1. **Which algorithm?** The code decides. The header `alg` was written by whoever sent the token, and `none` is one of its possible values.
2. **Is the signature right?** Calculate it again and compare with `hmac.compare_digest`, which takes the same time wherever the difference is.
3. **Who wrote it?** `iss` must be the portal.
4. **Is it for me?** `aud` must be this service. A token for another service is real and correctly signed, and is still not for you.
5. **Is it still valid?** `exp` must exist and be in the future.

The signature answers only the second question. [RFC 8725](https://datatracker.ietf.org/doc/html/rfc8725) collects these mistakes and others.

## Examples

Stockgate does not use tokens, so this lesson has its own folder. Copy it, in the folder that contains `application-security-study-guide`:

```bash
cp -r application-security-study-guide/practice/m03/mistakes-with-jwt my-jwt
cd my-jwt
python try_tokens.py
```

The file `validator.py` has the reader of the service of prices. This is its important function:

```python
def read_token(token, key, now):
    """Return the claims of the token."""
    head, body, signature = token.split(".")
    header, claims = json.loads(decode(head)), json.loads(decode(body))
    if header["alg"] == "HS256" and signature != sign(f"{head}.{body}", key):
        raise BadToken("wrong signature")
    return claims
```

The program `try_tokens.py` creates a new key, signs a good token for Ana, prepares seven bad ones and shows what the reader does with each. Before you look at the result, read the function again and mark which of the five questions it asks.

## Expected results

```text
good                          accepted as ana
claims changed after signing  refused: wrong signature
algorithm none, no signature  accepted as carla
expired                       accepted as ana
without exp                   accepted as ana
for another service           accepted as ana
from another issuer           accepted as ana
not a token                   internal error: ValueError
```

The reader passes the test that most people think of: someone changes the claims, and the signature no longer fits. The third line is the worst one. With `none` in the header, the signature is not even compared, and anyone can be Carla without the key. The next four have a right signature and should not be accepted here.

In real code, do not write this function. Use a maintained library, and tell it what you expect. In PyJWT, for example, the call receives `algorithms`, `audience` and `issuer`, and [an option](https://pyjwt.readthedocs.io/en/stable/api.html) lists the claims that must exist. The library makes the checks that you ask for, so you still need to know the five questions.

## Common errors

Reading the claims before the signature is checked: until then, they are only a text from a visitor. Checking `exp` only when it exists: a token without it lives forever. Putting private data in the token: it is encoded, not encrypted, and anyone who holds it can read it. Using a short word as the key: whoever has one token can try words on their own machine until the signature fits, and no limit sees it.

## Safety

The program creates its key at each run, and the tokens are worth nothing outside it. Never paste a real token in a site that "decodes" it: until it expires, whoever has it can use it.

## Guided activity

1. Repair `read_token` in your `validator.py`. The issuer is `stockgate` and the audience is `prices`. Only the first token may be accepted, and each of the others must end in `BadToken`, including the text that is not a token. Do not open `fixed.py` before you finish.
2. A colleague wants to replace the sessions of Stockgate with a JWT of 8 hours, "because it is more modern and saves a query". What happens to each thing that you built in this module: the logout, "Log out everywhere", the 30 minutes without use and the change of password?
3. Choose a session or a JWT, and give the reason: (a) a store with one server and pages; (b) a portal that calls four internal services in the name of the person, and each one must know who it is; (c) a link in an email that confirms an address once.

Compare with the [answer](../answers/README.md#common-mistakes-with-jwt).

## Summary

A signature says that the claims did not change, and nothing more. Choose the algorithm in the code, check the issuer, the audience and the expiry, and let a library do it. When one server has the database at hand and people must be able to leave, a session is simpler and safer.

## Navigation

[Guide](../../../README.md) · [Previous: A Second Factor](../a-second-factor/README.md)

# Sessions and Tokens

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

What the browser carries after the login, how each cookie attribute protects it and how it stops working.

## Session Identifier

A random text that says who is asking. Whoever has it is that person for the server, so nobody may guess it.

**Form**

```python
token = secrets.token_urlsafe(32)
```

**Example**

```python
token = secrets.token_urlsafe(32)
db.execute("INSERT INTO sessions (id, person, started, seen) VALUES (?, ?, ?, ?)",
           (hash_token(token), person, clock.now(), clock.now()))
```

**Caution:** Do not build it from the name, a counter or the clock, not even behind a hash. Never put it in an address: addresses stay in logs and in the history.

**Learn:** [Session Identifiers](../../modules/m03/session-identifiers/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

## Session Token Hash

Stores only the hash of the identifier, so that a copy of the database opens no session.

**Form**

```text
browser: the token          database: sha256(token)
```

**Example**

```python
def hash_token(token: str) -> str:
    """A fast hash is enough here, because nobody can guess 256 random bits. Passwords are different."""
    return hashlib.sha256(token.encode()).hexdigest()
```

**Caution:** A fast hash works only for a long random value. Do not copy this function for passwords.

**Learn:** [Session Identifiers](../../modules/m03/session-identifiers/README.md) · [Documentation](https://docs.python.org/3/library/secrets.html)

## Session Renewal at Login

Creates a new identifier at each login and ends the old one. It stops session fixation, where an attacker plants a known identifier and waits.

**Form**

```text
login accepted: end the old session, create another identifier, send the new cookie
```

**Example**

```python
def start(db: sqlite3.Connection, request: Request, response: Response, person: int) -> None:
    """Every login has a new identifier, and the old one of this browser stops working."""
    end(db, request)
    token = secrets.token_urlsafe(32)
```

**Caution:** Never accept an identifier that the server did not create. If your system has visitors with a session, renew it when they log in.

**Learn:** [Session Identifiers](../../modules/m03/session-identifiers/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

## HttpOnly

Tells the browser not to show the cookie to scripts, so that a script in the page cannot copy it and take it away.

**Form**

```http
Set-Cookie: name=value; HttpOnly
```

**Example**

```python
response.set_cookie(COOKIE, token, httponly=True, samesite="lax", secure=os.environ.get("STOCKGATE_HTTPS") == "1")
```

**Caution:** It does not stop XSS. The script stays in the page and makes requests, and the browser adds the cookie to them.

**Learn:** [Protecting the Session Cookie](../../modules/m03/protecting-the-session-cookie/README.md) · [Documentation](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)

## Secure

Sends the cookie only over HTTPS, so that someone on the network does not read it.

**Form**

```http
Set-Cookie: name=value; Secure
```

**Example**

```python
# Over HTTPS, set STOCKGATE_HTTPS=1 and the browser never sends the cookie without encryption.
secure = os.environ.get("STOCKGATE_HTTPS") == "1"
```

**Caution:** On a common `http` address the browser refuses the cookie, and the login seems not to work. Fix the address, and do not remove the attribute.

**Learn:** [Protecting the Session Cookie](../../modules/m03/protecting-the-session-cookie/README.md) · [Documentation](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)

## SameSite

Decides if the cookie travels in requests that start in another site. With `Lax`, a link brings it and a form sent by POST does not.

**Form**

```http
Set-Cookie: name=value; SameSite=Strict
Set-Cookie: name=value; SameSite=Lax
Set-Cookie: name=value; SameSite=None; Secure
```

**Example**

```http
Set-Cookie: stockgate_session=...; HttpOnly; Path=/; SameSite=lax
```

**Caution:** A site is wider than an origin: another subdomain is the same site. Use it together with a check of the form, and never change data with GET.

**Learn:** [Protecting the Session Cookie](../../modules/m03/protecting-the-session-cookie/README.md) · [Documentation](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)

## Session Expiration

Ends a session after some time without use and after a total time, so that a forgotten or stolen one does not live forever.

**Form**

```text
valid = seen less than IDLE ago, and started less than LONGEST ago
```

**Example**

```python
IDLE = 30 * 60
LONGEST = 8 * 60 * 60
```

**Caution:** The time counts on the server. An expiry only in the cookie is a request to the browser, and a copy of the cookie does not obey it.

**Learn:** [Ending a Session](../../modules/m03/ending-a-session/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

## Session Revocation

Deletes the session on the server at the logout, and all the sessions of a person when the password changes.

**Form**

```sql
DELETE FROM sessions WHERE id = :hash_of_the_token;
DELETE FROM sessions WHERE person = :person;
```

**Example**

```python
def end_all(db: sqlite3.Connection, person: int) -> None:
    db.execute("DELETE FROM sessions WHERE person = ?", (person,))
```

**Caution:** Deleting only the cookie leaves the session open for whoever has a copy. Prove the logout with the old cookie, and not with the browser.

**Learn:** [Ending a Session](../../modules/m03/ending-a-session/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

## JWT Validation

Checks that a signed token uses the expected algorithm, has a right signature, comes from the right issuer, is for this service and has not expired.

**Form**

```text
algorithm fixed in the code, then the signature, then iss, aud and exp
```

**Example**

```python
if claims["iss"] != ISSUER or claims["aud"] != AUDIENCE:
    raise BadToken("not from the portal or not for this service")
if claims["exp"] <= now:
    raise BadToken("expired")
```

**Caution:** Never take the algorithm from the token. In real code use a maintained library, and tell it the algorithms, the audience and the issuer. A token stays valid until it expires, even after a logout.

**Learn:** [Common Mistakes with JWT](../../modules/m03/mistakes-with-jwt/README.md) · [Documentation](https://datatracker.ietf.org/doc/html/rfc8725)

---

[Guide](../../README.md) · [Reference](../README.md) · [Previous: Passwords and Login](../passwords-and-login/README.md) · [Next: Access Control Patterns](../access-control-patterns/README.md)

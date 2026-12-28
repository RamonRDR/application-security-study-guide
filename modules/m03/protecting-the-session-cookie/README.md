# Protecting the Session Cookie

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Choose each cookie attribute by the attack that it stops

## Prerequisites

[Session Identifiers](../session-identifiers/README.md), with `app/sessions.py` ready.

## Concepts

Nobody can guess the identifier now. It can still be stolen from the place where it lives, the browser, or on its way to the server. When the portal sends a cookie, it can give the browser instructions, called attributes. Each one closes one path, and leaves others open:

| Attribute | The attack that it stops | What it does not stop |
|---|---|---|
| `HttpOnly` | A script in the page reads the cookie and sends it away | The same script makes requests from inside the page, and the browser adds the cookie |
| `Secure` | Someone on the network reads a request without HTTPS | Anything that happens in the browser or on the server |
| `SameSite=Lax` | Another site sends a form to the portal with your cookie | A link that opens a page, and attacks from the same site |

Two more attributes say where the cookie goes. `Path` chooses the addresses that receive it, and is not a defense: the pages of one site can reach each other. `Domain` makes the cookie travel to every subdomain. Without it, only the host that created the cookie receives it, and that is what we want.

A name that starts with `__Host-` turns these choices into a rule. The browser accepts such a cookie only with `Secure`, with `Path=/` and without `Domain`, so another subdomain cannot plant one in its place. [MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie) describes each attribute.

Scripts in a page and forms from another site have their own lessons in module M05. Here you only choose what the cookie does when they happen.

## Examples

Start the portal, log in as `ana`, press F12 and type this in the console. It is what a script in the page would do:

```text
document.cookie
```

The same proof as a test, in `tests/test_security.py`:

```python
def test_the_cookie_is_closed_to_scripts(visitor):
    answer = visitor.post("/login", data={"name": "ana", "password": "ana-practice"}, follow_redirects=False)
    cookie = answer.headers["set-cookie"]
    assert "HttpOnly" in cookie and "SameSite=lax" in cookie
```

In `app/sessions.py`, replace the last two lines of `start`, the comment and `set_cookie`:

```python
    # Over HTTPS, set STOCKGATE_HTTPS=1 and the browser never sends the cookie without encryption.
    response.set_cookie(COOKIE, token, httponly=True, samesite="lax", secure=os.environ.get("STOCKGATE_HTTPS") == "1")
```

`Secure` is a setting because the practice portal has no HTTPS. In a real service it is always on.

## Expected results

Before the fix, the console shows the session, and the test fails. After it, the console shows an empty text, the test passes and the checker accepts `cookie-readable-by-scripts`. We tried it in Chromium 159, at `http://127.0.0.1:8000`:

| Setting | `document.cookie` | `fetch("/orders")` in the console |
|---|---|---|
| Before | The whole identifier | 200 |
| `HttpOnly` | Empty | 200 |
| `HttpOnly` and `Secure`, without HTTPS | Empty | 200 |

Read the last column. `HttpOnly` keeps the identifier inside the browser, and a script still acts as Ana while the page is open. The last line is an exception for your own machine: Chromium accepts a `Secure` cookie on a local address without HTTPS. On any other `http` address, it refuses the cookie. Programs and other browsers may not make this exception.

## Common errors

Believing that `HttpOnly` stops XSS: it only stops the theft of the cookie. Setting `Domain` "to be explicit": it opens the cookie to every subdomain. Trusting the default of the browser for `SameSite`: not every browser has the same one, so write it. FastAPI already sends `Lax` by itself, and a written choice is harder to lose. Finding that the login "does not work" after `Secure`: the site is probably on `http`.

## Safety

Read only the cookie of your own practice session. Never paste in the console a text that someone sent you: it runs with your session, and this is a common way to steal accounts.

## Guided activity

1. For each case, name the attribute that helps, or say that none does: (a) a comment with a script tries to send the cookie to another server; (b) a person uses the portal in a café and types the address without `https`; (c) a page of another site sends a hidden form to `/orders/2/price`; (d) someone copies the file `data/stockgate.db`; (e) a script in a comment changes a price while Ana reads it.
2. Change `COOKIE` to `__Host-stockgate_session` and start the portal without `STOCKGATE_HTTPS`. Predict what happens when Ana logs in, and then try it in the browser. Undo the change.
3. Write the line `Set-Cookie` for the session of a bank, at `https://bank.example`, that does not need to be opened from links of other sites. Explain each part.

Compare with the [answer](../answers/README.md#protecting-the-session-cookie).

## Summary

Choose each attribute by an attack: `HttpOnly` against scripts that read, `Secure` against the network, `SameSite` against other sites. Leave `Domain` out. None of them fixes a page that runs the script of someone else.

## Navigation

[Guide](../../../README.md) · [Previous: Session Identifiers](../session-identifiers/README.md) · [Next: Ending a Session](../ending-a-session/README.md)

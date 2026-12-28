# Forms from Another Site

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Prove a CSRF and refuse forms that did not come from the portal

## Prerequisites

[Content Security Policy](../content-security-policy/README.md) and the folder `other-site`.

## Concepts

The first lesson ended with a warning: another page may act without seeing. A form is the simplest way. Any page of the internet may have a form that sends to Stockgate, and the browser of Ana adds her cookie. The portal receives a correct request, from a person with a valid session, that the person never wanted. This is CSRF, cross-site request forgery.

In M03 you chose `SameSite=Lax`, and it stops this form when it comes from another **site**. It does not stop another port or another subdomain, which are the same site. It also does nothing when a simple link changes data, because `Lax` lets links pass. So the portal needs its own proof that a form came from one of its pages:

- **What the browser says.** In a form, it writes `Origin`, and modern browsers also write `Sec-Fetch-Site`. The page cannot change these headers. If they name another origin, refuse.
- **What only our pages know.** Each form has a hidden field with a token, made from the session. Another page can send a form, but it cannot read ours, so it does not know the token.

The second still works when an old browser sends no header. The [cheat sheet of OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html) compares the options.

All of this protects the requests that change something. So one rule comes first: **GET never changes data.**

## Examples

Create `offer.html` in `other-site`. Ana sees one button and nothing about Stockgate:

```html
<!doctype html>
<h1>Cheap boxes</h1>
<form method="post" action="http://127.0.0.1:8000/profile">
  <input type="hidden" name="phone" value="555-0666">
  <input type="hidden" name="greeting" value="Hello">
  <button>Show the price list</button>
</form>
```

Start the portal and the other site, log in as Ana, open `http://127.0.0.1:9000/offer.html` and press the button. Then write the proof in `tests/test_security.py`:

```python
def test_a_form_of_another_site_changes_nothing(log_in):
    ana = log_in("ana")
    form = {"phone": "555-0666", "greeting": "Hello"}
    assert ana.post("/profile", data=form, headers={"Origin": "http://127.0.0.1:9000"}).status_code == 403
    assert ana.post("/profile", data={**form, "form_token": "x"}).status_code == 403
    assert "555-0666" not in ana.get("/profile").text
```

The check needs to know the rule of each address. In `app/policy.py`, add this function above `check_access`, and use `rule = rule_of(request)` as the first line of `check_access`:

```python
def rule_of(request: Request) -> str | set[str] | None:
    return RULES.get(f"{request.method} {request.scope['route'].path}")
```

Create `app/forms.py`:

```python
"""Accept a form only when it left a page of the portal. The browser sends the cookie; that is not a proof."""
import hashlib
import hmac
from urllib.parse import urlsplit

from fastapi import HTTPException, Request

from app.policy import ANYONE, PARTNER, rule_of
from app.sessions import COOKIE


def token_of(session: str) -> str:
    """A text that only the portal and its own pages know. It changes with the session, and it does not reveal it."""
    return hmac.new(session.encode(), b"form", hashlib.sha256).hexdigest()


def token_for_pages(request: Request) -> dict[str, str]:
    """Every page receives `form_token` from here."""
    return {"form_token": token_of(request.cookies.get(COOKIE, ""))}


def came_from_another_site(request: Request) -> bool:
    """Browsers write these two headers, and a page cannot change them. Other programs may not send them."""
    if request.headers.get("sec-fetch-site", "same-origin") not in ("same-origin", "none"):
        return True
    origin = request.headers.get("origin")
    return origin is not None and urlsplit(origin).netloc != request.headers.get("host")


async def check_form(request: Request) -> None:
    """Run before every function, after check_access. A new form is protected without anyone remembering it."""
    rule = rule_of(request)
    if request.method in ("GET", "HEAD") or rule == PARTNER:
        return
    if came_from_another_site(request):
        raise HTTPException(403, "This form came from another site")
    if rule == ANYONE:
        # There is no session yet, so there is no token either.
        return
    sent = str((await request.form()).get("form_token", ""))
    if not hmac.compare_digest(sent.encode(), token_of(request.cookies.get(COOKIE, "")).encode()):
        raise HTTPException(403, "This form did not come from a page of your session. Open the page again")
```

The carrier that calls `/webhooks/deliveries` is not a browser and has no cookie to abuse, so it is outside the check. In `app/main.py`, import `check_form`, give it to the whole application, after `check_access`, and delete the mark `form-sent-by-another-site`:

```python
from app.forms import check_form


    app = FastAPI(title="Stockgate", version=__version__, openapi_url=None,
                  dependencies=[Depends(check_access), Depends(check_form)])
```

Now the pages. In `app/pages.py`, give the token to every template:

```python
from app.forms import token_for_pages

pages = Jinja2Templates(directory=Path(__file__).parent / "templates", context_processors=[token_for_pages])
```

In `app/templates/profile.html`, write this line right after the tag of the form:

```html
  <input type="hidden" name="form_token" value="{{ form_token }}">
```

The other forms receive the same line. Copy the ready templates:

```bash
cp ../application-security-study-guide/stockgate/0.5/app/templates/*.html app/templates/
```

Run the tests now. Many old ones fail, because they send forms that no page created. They have to behave like a browser. In `tests/conftest.py`, add these imports and this class, and use `Browser(` in the place of `TestClient(` inside `log_in`:

```python
from app.forms import token_of
from app.sessions import COOKIE


class Browser(TestClient):
    """Like a person who uses the pages: every form has the token of the session."""

    def request(self, method, url, *, data=None, **rest):
        if method == "POST":
            data = {"form_token": token_of(self.cookies.get(COOKIE) or ""), **(data or {})}
        return super().request(method, url, data=data, **rest)
```

## Expected results

Before the fix, the test fails with `assert 200 == 403`, and Ana lands on her profile with a phone that she did not choose. We pressed the button in Chromium 159, on Linux:

| Address of the offer | Before | After |
|---|---|---|
| `http://127.0.0.1:9000`, same site | The phone becomes `555-0666` | 403, `This form came from another site` |
| `http://localhost:9000`, another site | 401, `Log in first` | 401, `Log in first` |

The last line is `SameSite=Lax` doing its part. All the tests pass again after the change in `conftest.py`, and the checker accepts `form-sent-by-another-site`, with the 13 normal uses.

## Common errors

A hidden field that nobody checks: it is decoration. Refusing a request because `Origin` is missing in an address for other systems: programs do not send it. Putting the token in the address of a link: it stays in the history and in the logs. Accepting only the token of the last page load: two open tabs stop working. "Open the page again" right after a login in another tab: the session changed, so the old page has an old token. This is correct.

## Safety

The offer changes an invented phone, in your copy, and that is enough. A form like this, on a page that a real person opens, acts in the name of that person. Delete the folder `data` when you finish, to have the old phone again.

## Guided activity

1. Three colleagues propose other fixes. For each one, say if the attack still works and why: (a) accept the form when `Origin` starts with `http://127.0.0.1`; (b) add a hidden field with the value `1f0c` to the form, and require exactly this value; (c) only change the cookie to `SameSite=Strict`.
2. Nortefrio wants a link in an email, `GET /orders/2/approve`, "so that Carla approves with one click". What do the defenses of this lesson do with it? Propose another flow with one more click.
3. Bruno also has an account, so he can read a real token in his own page. Write a test that puts the token of Bruno in a form sent with the session of Ana. What does the portal answer, and which line decides it?

Compare with the [answer](../answers/README.md#forms-from-another-site).

## Summary

A valid cookie proves who, and not that the person wanted it. Refuse a form when the browser names another origin, require a token of the session and check both in one place for the whole application. Keep `SameSite` as one more layer, and never change data with GET.

## Navigation

[Guide](../../../README.md) · [Previous: Content Security Policy](../content-security-policy/README.md) · [Next: CORS without Holes](../cors-without-holes/README.md)

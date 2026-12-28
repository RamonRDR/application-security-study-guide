# Browser Attacks

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

What another page or an inserted script can do with the browser of a person, and the defense for each case.

## Same-Origin Policy

The rule of the browser that stops a page from reading the answers of another origin. The origin is the scheme, the host and the port.

**Form**

```text
origin = scheme + host + port
```

**Example**

```text
http://127.0.0.1:8000    the portal
http://127.0.0.1:9000    another origin, same site
http://localhost:8000    another origin, another site
```

**Caution:** It stops the reading, and usually not the sending. A form of another site still reaches your server.

**Learn:** [What the Browser Trusts](../../modules/m05/what-the-browser-trusts/README.md) · [Documentation](https://developer.mozilla.org/en-US/docs/Web/Security/Same-origin_policy)

## Stored XSS

A text saved by a visitor runs as a script in the browser of whoever opens the page, with the session of that person.

**Form**

```text
a visitor saves a text, the page writes it as HTML, the browser of another person runs it
```

**Example**

```python
@pytest.mark.parametrize("text", ["<script>practice()</script>", '<img src="x" onerror="practice()">', "<b>bold</b>"])
def test_a_comment_is_text(log_in: LogIn, text: str) -> None:
    ana = log_in("ana")
    page = ana.post("/orders/1/comments", data={"text": text}).text
    assert text not in page and "&lt;" in page
```

**Caution:** Removing the word `script` from the text does not fix it, because an image can run code too. Escape the text when the page is written.

**Learn:** [Scripts in a Comment](../../modules/m05/scripts-in-a-comment/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)

## Jinja2 Autoescape

Writes each value of a template in a form that the browser shows and does not obey. FastAPI turns it on for files with the end `.html`.

**Form**

```html
<p>{{ value }}</p>
<input value="{{ value }}">
```

**Example**

```html
<ul>{% for comment in comments %}<li>{{ comment.author }}: {{ comment.text }}</li>{% endfor %}</ul>
```

**Caution:** The filter `safe` turns it off for that value. Always write quotes around an attribute, and for an address in `href` accept only `http` and `https`.

**Learn:** [Scripts in a Comment](../../modules/m05/scripts-in-a-comment/README.md) · [Documentation](https://jinja.palletsprojects.com/en/stable/templates/)

## CSRF

Another site sends a form to yours, and the browser adds the cookie of the person. The server sees a valid session and a request that nobody wanted.

**Form**

```text
a cookie proves who sent it, and not that the person wanted to
```

**Example**

```python
def test_a_form_without_the_token_changes_nothing(portal: FastAPI, log_in: LogIn) -> None:
    ana, bruno = log_in("ana"), log_in("bruno")
    another = token_of(bruno.cookies["stockgate_session"])
    for token in ("", "x", another, "ñ"):
        assert ana.post("/profile", data={**NEW, "form_token": token}).status_code == 403
    assert "555-0666" not in ana.get("/profile").text
```

**Caution:** A change made with GET escapes most defenses, because a link or an image is enough. An XSS in your page defeats all of them.

**Learn:** [Forms from Another Site](../../modules/m05/forms-from-another-site/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)

## CSRF Token

A hidden text in each form that only your own pages know. A form of another site cannot have it.

**Form**

```html
<input type="hidden" name="form_token" value="{{ form_token }}">
```

**Example**

```python
def token_of(session: str) -> str:
    """A text that only the portal and its own pages know. It changes with the session, and it does not reveal it."""
    return hmac.new(session.encode(), b"form", hashlib.sha256).hexdigest()
```

**Caution:** Check it in one place for the whole application, or the next form is forgotten. The token must belong to the session: one of another person is wrong.

**Learn:** [Forms from Another Site](../../modules/m05/forms-from-another-site/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)

## Sec-Fetch-Site and Origin Check

Reads two headers that the browser writes and a page cannot change, and refuses a form that came from another site.

**Form**

```http
Sec-Fetch-Site: same-origin | same-site | cross-site | none
Origin: https://portal.example
```

**Example**

```python
def came_from_another_site(request: Request) -> bool:
    """Browsers write these two headers, and a page cannot change them. Other programs may not send them."""
    if request.headers.get("sec-fetch-site", "same-origin") not in ("same-origin", "none"):
        return True
    origin = request.headers.get("origin")
    return origin is not None and urlsplit(origin).netloc != request.headers.get("host")
```

**Caution:** Old browsers and other programs may not send them, so a missing header is not a proof. Keep the token too. Compare the whole host, and never the beginning or the end of it.

**Learn:** [Forms from Another Site](../../modules/m05/forms-from-another-site/README.md) · [Documentation](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Sec-Fetch-Site)

## CORS Origin Allowlist

Lets one known origin read private answers. It opens a part of what the browser closes, so a service that no other origin needs has none.

**Form**

```http
Access-Control-Allow-Origin: https://app.example
Access-Control-Allow-Credentials: true
Vary: Origin
```

**Example**

```python
ALLOWED = {PARTNER}


def rule_e(origin):
    headers = {"Vary": "Origin"}
    if origin in ALLOWED:
        headers.update(allow(origin))
    return headers
```

**Caution:** Repeating any origin, accepting `null` or comparing only the end of the name opens the data to strangers. CORS does not stop programs that are not browsers.

**Learn:** [CORS without Holes](../../modules/m05/cors-without-holes/README.md) · [Documentation](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS)

## Clickjacking

Another site shows your page, invisible, inside its own. The person presses a button that they see, and the click falls on one of yours.

**Form**

```html
<iframe src="https://portal.example/orders/2" style="opacity: 0"></iframe>
```

**Example**

```http
Content-Security-Policy: default-src 'none'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'
X-Frame-Options: DENY
```

**Caution:** The token of the form does not help, because the form is real and has the right token. Only the refusal to be inside another page does.

**Learn:** [Pages inside Pages](../../modules/m05/pages-inside-pages/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Clickjacking_Defense_Cheat_Sheet.html)

---

[Guide](../../README.md) · [Reference](../README.md) · [Previous: Access Control Patterns](../access-control-patterns/README.md) · [Next: Security Headers](../security-headers/README.md)

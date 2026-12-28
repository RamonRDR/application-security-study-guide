# M05: Answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## What the Browser Trusts

1. The path never counts:

| Address | Same origin | Same site | Why |
|---|---|---|---|
| (a) | Yes | Yes | Only the path is different |
| (b) | No | No | The scheme is different, and it counts for both |
| (c) | No | Yes | Another port |
| (d) | No | Yes | Another subdomain of the same registered domain |
| (e) | No | No | The registered domain is `other-site.example`. A name is read from the end |

2. From `127.0.0.1:9000` nothing changes: the button causes a 200 and the link opens the orders, because it is the same site. From `localhost:9000` the button still causes a 401, and now the link also shows `Log in first`. `Strict` does not send the cookie even when a person follows a link. It says nothing about another port. We checked it in Chromium 159.

3. A good answer names actions, not reading. For example: a hidden form that changes the phone of Ana, sent from an address of the same site; the page of an order shown inside the other page, so that Carla presses "Approve" without knowing it. Later lessons of this module prove these two. "It reads the prices" is wrong here: the browser stops it.

[Back to the lesson](../what-the-browser-trusts/README.md)

## Scripts in a Comment

1. The first run shows eight problems. The third line needs no quote and no tag, and the fifth has no character that an escape changes:

```text
item   <b>Boxes</b>             the text created an element or an attribute
item   Nuts & bolts < 5 mm      ok
note   x onfocus=practice()     the text created an element or an attribute
note   x" onfocus="practice()   the text created an element or an attribute
site   JavaScript:practice()    the text is an address that runs
site   #" onclick="practice()   the text created an element or an attribute
color  "; practice(); "         the text became code of the script
color  </script><b>blue</b>     the text created an element or an attribute
color  dark "sea" blue          the text became code of the script
```

One solution, which is also in `fixed.py`. `python try_label.py fixed` runs it, and the nine lines end in `ok`:

```python
def web_address(text: str) -> str:
    """Escaping does not change what an address does, so only two schemes are accepted."""
    return text if urlsplit(text).scheme in ("http", "https") else "#"


def script_value(text: str) -> str:
    """A JSON text, without the sign that could close the script."""
    return json.dumps(text).replace("<", "\\u003c")


def label(item: str, note: str, site: str, color: str) -> str:
    return f"""<!doctype html>
<h1>{escape(item)}</h1>
<input name="note" value="{escape(note)}">
<a href="{escape(web_address(site))}">Site of the supplier</a>
<script>const color = {script_value(color)};</script>
"""
```

The last line of the exercise is not an attack. It is an honest color with quotes, and it breaks the first version too: a correct escape also fixes common mistakes. In a real page, do not write HTML with `f"..."`. A template with automatic escape does the first two places. In Jinja2, the filter `tojson` does the fourth. The address remains your decision.

2. Two good ways. Accept a small notation, such as `*bold*`: escape the whole text first, and only then change the asterisks into a tag that the portal writes. Or accept HTML and pass it through a maintained library that rebuilds it from a short list of tags and attributes, kept up to date. Your own filter with regular expressions is not a third way: a browser accepts broken HTML that your expression does not expect.

3. One solution, with `import re`, `from pathlib import Path` and `from app import pages` at the top. It also looks for `autoescape`, which can turn the protection off for a whole block:

```python
def test_no_template_turns_the_escape_off():
    folder = Path(pages.__file__).parent / "templates"
    assert not [path.name for path in folder.glob("*.html")
                if re.search(r"\|\s*safe|autoescape", path.read_text(encoding="utf-8"))]
```

[Back to the lesson](../scripts-in-a-comment/README.md)

## Content Security Policy

1. We tried the four in Chromium 159:

- (a) It passes. The policy limits what is loaded and run, and not the HTML itself.
- (b) It stops, by `default-src 'none'`. An image is also a way to send data out, inside its address.
- (c) The form appears, and sending it is blocked by `form-action 'self'`.
- (d) It passes. A person who follows it leaves the portal. No directive replaces the escape.

2. One solution, which is also in `fixed.py`. Create the nonce inside the function, with `import secrets` at the top, so that each answer has another one:

```python
def answer() -> tuple[str, str]:
    nonce = secrets.token_urlsafe(16)
    policy = f"default-src 'none'; script-src 'nonce-{nonce}'; base-uri 'none'; report-uri /reports"
    page = f"""<!doctype html>
<title>Total</title>
<p>Script of the page: <b id="own">did not run</b></p>
<p>Inserted script: <b id="inserted">did not run</b></p>
<script nonce="{nonce}">document.getElementById("own").textContent = "ran"</script>
{INSERTED}
"""
    return policy, page
```

The page now shows `ran` in the first line and `did not run` in the second. If you wrote the nonce in the inserted script too, you trusted a text because of the place where it was.

3. Both scripts run again, and the browser sends a report about the inserted one. We shortened it:

```text
report: '{"csp-report":{"document-uri":"http://127.0.0.1:9100/", [...] "disposition":"report","blocked-uri":"inline","line-number":6, [...]}}'
```

An example of plan:

1. Send the strict policy in report-only mode to all the pages, and collect the reports for some weeks.
2. Group them. Move the scripts of the shop to files or give them a nonce, and list the hosts that are really needed.
3. Block first in the pages that matter most and change least, such as the payment.
4. Block in all of them, and keep the reports on, because a new report may be a mistake of a colleague or an attack.

A good plan watches before it blocks, removes `'unsafe-inline'` instead of accepting it forever, and treats the reports as texts of visitors. The page uses `report-uri`, which is old and simple. The standard now prefers [`report-to`](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/report-to), and a real service may send both.

[Back to the lesson](../content-security-policy/README.md)

## Forms from Another Site

1. The attack works in all three:

- (a) `http://127.0.0.1:9000` starts with that text, and so does `http://127.0.0.1.other-site.example`. Compare the whole value.
- (b) The value is the same for everybody. Bruno reads it in his own page and writes it in the false form.
- (c) `Strict` also compares sites, and port 9000 of the same host is the same site. It would help against `localhost:9000`, where `Lax` was already enough for a form.

2. They do nothing. `check_form` lets every GET pass, and `Lax` sends the cookie with a link. Any page with a link to this address, with any text, makes Carla approve. Programs that open links to look for viruses or to show a preview may also do it, if they have a session. A good flow: the email has a link to `GET /orders/2`, which only shows the order, and Carla presses the button "Approve 3500 cents" there. It is a POST with the token, and Carla sees the price before the decision.

3. One solution, with `from app.forms import token_of` at the top. A token in `data` replaces the one that `Browser` adds:

```python
def test_the_token_of_bruno_does_not_work_for_ana(log_in):
    ana, bruno = log_in("ana"), log_in("bruno")
    form = {"phone": "555-0666", "greeting": "Hello", "form_token": token_of(bruno.cookies["stockgate_session"])}
    assert ana.post("/profile", data=form).status_code == 403
    assert "555-0666" not in ana.get("/profile").text
```

The answer is 403. The line with `hmac.compare_digest` decides: it calculates the token of the session that came in the cookie, which is the one of Ana. The test sends no `Origin`, so here the token works alone.

[Back to the lesson](../forms-from-another-site/README.md)

## CORS without Holes

1. All four accept someone else:

```text
origin of the page                                  A  B  C  D  E
https://app.nortefrio.example                       R  R  R  R  -
https://other-site.example                          R  -  -  -  -
null                                                R  R  -  -  -
https://evilnortefrio.example                       R  -  R  -  -
https://app.nortefrio.example.other-site.example    R  -  -  R  -
http://app.nortefrio.example                        R  -  R  -  -
```

The last line is easy to forget. Without HTTPS, someone on the same network can write the answers of `http://app.nortefrio.example`, and rule C lets that page read the private data.

2. One solution, which is also in `fixed.py`. `python try_origins.py fixed` runs it:

```python
ALLOWED = {PARTNER}


def rule_e(origin):
    headers = {"Vary": "Origin"}
    if origin in ALLOWED:
        headers.update(allow(origin))
    return headers
```

A second partner is one more line in `ALLOWED`. When the list grows, that is good: somebody has to write each name.

3. The first: every origin. The browser refuses `*` with cookies, so the middleware, in the version of this guide, helps too much: it answers with the origin that asked. We sent `https://other-site.example` and received it back, with the permission for credentials. The second: any name that ends in those letters, such as `https://evilnortefrio.example`, because `.*` accepts everything, and the dot before `example` accepts any character. A better one:

```python
app.add_middleware(CORSMiddleware, allow_origins=["https://app.nortefrio.example"], allow_credentials=True)
```

A good answer also asks first if the cookie is needed at all. If the data is public, `*` without credentials is simpler and safe.

[Back to the lesson](../cors-without-holes/README.md)

## Pages inside Pages

1. (a) Yes. `default-src` says nothing about who shows the page. (b) Yes. The value is obsolete, the browser ignores the header, and nothing is left. (c) Yes. The policy names that site, and the old header is ignored. We tried the same pair on two local ports in Chromium 159, and the page appeared. (d) No. Only pages of the same origin may show it.

2. An example of design:

- A new page, `/waiting`, only for the staff, with a number and a list of items. The other pages keep `'none'`.
- It sends `frame-ancestors https://intranet.nortefrio.example` and no `X-Frame-Options`, because the old header cannot name a partner.
- It has no form. Each item is a link that opens the portal in a new tab, with `target="_blank"`, and the approval happens there, with the address of the portal visible.
- The two names are the same site, so `SameSite=Lax` stays as it is. With a partner of another domain, the cookie would need `SameSite=None`, and that weakens every page.

A good answer opens one page and not the portal, names one exact origin, has no button that changes data and says what happens to the cookie.

3. For example: "The token proves that the form came from our page, and in this attack it did. The person was deceived about what they were pressing, and only the browser can prevent that, by not showing our page there."

[Back to the lesson](../pages-inside-pages/README.md)

## Headers with a Reason

1. The 403 of the stranger and the 500. Both are created inside `only_this_machine`, which is now the outer one, so they leave without passing through your function. The 401, the 404 and the redirect come from inside, and they keep the headers. The last middleware added is the first to receive the request and the last to touch the answer.

2. An example of review:

- `Cross-Origin-Resource-Policy: same-origin` breaks it: the photos disappear from the sites of the suppliers. Send `cross-origin`.
- `Cache-Control: no-store` hurts it: every visit downloads every photo again. Public files want a long cache, such as `public, max-age=86400`.
- `nosniff` is the important one here, and the right `Content-Type` in each photo.
- The policy, the frames, the referrer and the window do no harm, and they do little for a photo. Keeping the strict policy is cheap, in case a file is opened as a page.

A good answer finds the first two, gives a value for each and does not say "remove everything".

3. Whoever visits the main site can no longer open the printer page: the browser changes `http` to `https`, and nobody answers there. Removing the header does not help, because each browser remembers it for up to one year. A plan:

1. List the subdomains, and give HTTPS to the printer or a name outside this domain.
2. Send `max-age=300`, without subdomains, and watch.
3. Raise it to a week, add `includeSubDomains`, and then raise it to a year.
4. If something goes wrong, send `max-age=0` over HTTPS. It works only for the browsers that visit again.

4. The tests of the stage pass in your portal. The differences that remain should be small: the number of the version, comments, and what you did in your own way in the earlier modules. Look at each one and decide if yours is a choice or something that you forgot. The marks that are still in the code wait for modules M06, M07 and M08.

[Back to the lesson](../headers-with-a-reason/README.md)

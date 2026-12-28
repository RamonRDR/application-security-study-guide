# Pages inside Pages

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Stop another site from showing the portal inside its own page

## Prerequisites

[CORS without Holes](../cors-without-holes/README.md), the file `app/headers.py` and the folder `other-site`.

## Concepts

A page can show another page inside it, in an `iframe`. The outer page cannot read the inner one, because the origins are different. But it chooses the size, the position and the transparency of the frame. It can make the portal invisible and put its own drawing in the same place. Carla believes that she presses "Show the prices", and the click falls on "Approve 3500 cents". This is clickjacking.

Look at what the last defenses do here. The form is real, it is in a real page of the portal, and it has the right token. `Origin` is the portal. Everything is true, except what Carla sees. **The page has to refuse to be inside another one.** Two headers say it:

| | `frame-ancestors` in the policy | `X-Frame-Options` |
|---|---|---|
| Nobody | `'none'` | `DENY` |
| Only the same origin | `'self'` | `SAMEORIGIN` |
| A partner | Its origin, such as `https://intranet.nortefrio.example` | Not possible. [`ALLOW-FROM` is obsolete](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Frame-Options), and browsers ignore it |

When both exist, the [HTML standard](https://html.spec.whatwg.org/multipage/speculative-loading.html#the-x-frame-options-header) tells the browser to ignore the old one. Keep it only for old browsers, and with the same meaning. One detail: [`default-src 'none'` does not cover frames](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/frame-ancestors) around the page. Your strict policy still allows them.

## Examples

Create `frame.html` in `other-site`. The frame is visible here. We only need to prove that the portal accepts it:

```html
<!doctype html>
<h1>Cheap boxes</h1>
<p>Press the button to see our prices.</p>
<iframe src="http://127.0.0.1:8000/orders/2" width="700" height="500"></iframe>
```

Start the portal and the other site. Log in as `carla`, open `http://127.0.0.1:9000/frame.html` and press "Approve 3500 cents" inside the frame. Then write the test, in `tests/test_security.py`:

```python
def test_no_other_page_shows_the_portal(log_in):
    headers = log_in("ana").get("/orders/2").headers
    assert "frame-ancestors 'none'" in headers.get("content-security-policy", "")
    assert headers.get("x-frame-options") == "DENY"
```

Change `HEADERS`, in `app/headers.py`, and delete the mark `page-inside-another-page` of `app/main.py`:

```python
HEADERS = {
    # The pages have no script, style, image or connection. A script that enters by mistake does not run.
    "Content-Security-Policy": "default-src 'none'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'",
    # The same as frame-ancestors, for old browsers.
    "X-Frame-Options": "DENY",
}
```

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py page-inside-another-page
```

## Expected results

Before the fix, the click inside the page of the other site approves the order. You can see it in the portal:

```text
Serra Azul: Packing tape, 3500 cents, approved
```

After it, the frame has no portal, and the console of Chromium 159, on Linux, explains:

```text
Framing 'http://127.0.0.1:8000/' violates the following Content Security Policy directive:
"frame-ancestors 'none'". The request has been blocked.
```

The tests pass, and the checker finds no problem. From `localhost:9000`, the frame showed only `Log in first` even before the fix, because `SameSite=Lax` does not send the cookie to a frame of another site.

## Common errors

Writing `frame-ancestors` in a `meta` tag of the page: browsers ignore it there. Protecting only the page of the list: the button is in the page of the order. Confusing it with `frame-src`, which says what our pages may show inside them. A script that checks if the page is alone: the outer page can switch the scripts of the frame off, and our policy has no scripts anyway.

## Safety

The visible frame is the whole proof. There is no need to hide it or to align a false button. In a report about a system that you may test, "this page accepts to be inside another, and it has this button" is enough. Delete the folder `data` to open order 2 again.

## Guided activity

1. For each answer of a server, say if a modern browser lets `https://other-site.example` show the page: (a) `Content-Security-Policy: default-src 'none'`; (b) `X-Frame-Options: ALLOW-FROM https://intranet.nortefrio.example`; (c) `X-Frame-Options: DENY` together with `Content-Security-Policy: frame-ancestors https://other-site.example`; (d) `Content-Security-Policy: frame-ancestors 'self'`.
2. The intranet of Nortefrio, at `https://intranet.nortefrio.example`, wants to show the orders that wait for approval inside its first page. The portal is at `https://stockgate.nortefrio.example`. Design it: which page may be framed, which header it sends, what it may contain and what must stay out of it.
3. Explain to a colleague, in two sentences, why the token of the forms does not stop clickjacking.

Compare with the [answer](../answers/README.md#pages-inside-pages).

## Summary

A frame lets another page choose what a person sees around your buttons. Refuse frames in every answer with `frame-ancestors 'none'`, and repeat it with `X-Frame-Options` for old browsers. If a page really must be inside another, open that page only, to that origin only, and keep the dangerous buttons out.

## Navigation

[Guide](../../../README.md) · [Previous: CORS without Holes](../cors-without-holes/README.md) · [Next: Headers with a Reason](../headers-with-a-reason/README.md)

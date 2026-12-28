# Security Headers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

What each header asks of the browser, the value that Stockgate sends and what it costs.

## Content-Security-Policy

Tells the browser what a page may load and run. A script that enters when the escape fails does not run.

**Form**

```http
Content-Security-Policy: directive source source; directive source
```

**Example**

```http
Content-Security-Policy: default-src 'none'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'
```

**Caution:** `'unsafe-inline'` for scripts gives back most of what the policy took from the attacker. For a script inside the page, use a nonce that is new in each answer.

**Learn:** [Content Security Policy](../../modules/m05/content-security-policy/README.md) · [Documentation](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy)

## frame-ancestors

The directive of the policy that says who may show this page inside another one. It stops clickjacking.

**Form**

```http
Content-Security-Policy: frame-ancestors 'none'
Content-Security-Policy: frame-ancestors 'self'
Content-Security-Policy: frame-ancestors https://partner.example
```

**Example**

```python
assert "frame-ancestors 'none'" in HEADERS["Content-Security-Policy"]
```

**Caution:** `default-src 'none'` does not cover it, so write it. It works only in the header, and not in a `meta` tag of the page.

**Learn:** [Pages inside Pages](../../modules/m05/pages-inside-pages/README.md) · [Documentation](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/frame-ancestors)

## X-Frame-Options

The older way to refuse to be shown inside another page. Keep it for old browsers, with the same meaning as the policy.

**Form**

```http
X-Frame-Options: DENY
X-Frame-Options: SAMEORIGIN
```

**Example**

```http
X-Frame-Options: DENY
```

**Caution:** `ALLOW-FROM` is obsolete, and modern browsers ignore the whole header when they find it. To accept a partner, use `frame-ancestors`.

**Learn:** [Pages inside Pages](../../modules/m05/pages-inside-pages/README.md) · [Documentation](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Frame-Options)

## X-Content-Type-Options

Tells the browser to believe the declared type and not to guess another from the content. A document that looks like a page is not opened as one.

**Form**

```http
X-Content-Type-Options: nosniff
```

**Example**

```http
Content-Type: application/pdf
X-Content-Type-Options: nosniff
```

**Caution:** The declared type must be right. If the type comes from the visitor and says `text/html`, the browser obeys it. Scripts and styles with a wrong type stop working.

**Learn:** [Headers with a Reason](../../modules/m05/headers-with-a-reason/README.md) · [Documentation](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Content-Type-Options)

## Referrer-Policy

Decides how much of the address of your page goes to the next site. Another site does not learn which order was open.

**Form**

```http
Referrer-Policy: same-origin
Referrer-Policy: strict-origin-when-cross-origin
```

**Example**

```http
Referrer-Policy: same-origin
```

**Caution:** `no-referrer` looks stricter, and then the browser sends `Origin: null` in your own forms. A portal that checks the origin refuses its own login.

**Learn:** [Headers with a Reason](../../modules/m05/headers-with-a-reason/README.md) · [Documentation](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Referrer-Policy)

## Cross-Origin-Resource-Policy

Stops another origin from loading your answer as an image, a script or another resource of its page.

**Form**

```http
Cross-Origin-Resource-Policy: same-origin
Cross-Origin-Resource-Policy: same-site
Cross-Origin-Resource-Policy: cross-origin
```

**Example**

```http
Cross-Origin-Resource-Policy: same-origin
```

**Caution:** It is not CORS: it closes the loading of a resource, and does not open a reading. Images that other sites must show need another value.

**Learn:** [Headers with a Reason](../../modules/m05/headers-with-a-reason/README.md) · [Documentation](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cross-Origin-Resource-Policy)

## Cross-Origin-Opener-Policy

Separates your window from a page of another origin that opened it, so that page keeps no control over it.

**Form**

```http
Cross-Origin-Opener-Policy: same-origin
Cross-Origin-Opener-Policy: same-origin-allow-popups
```

**Example**

```http
Cross-Origin-Opener-Policy: same-origin
```

**Caution:** A login or a payment that opens a window of another site may stop working. Try that path before you send the header to everyone.

**Learn:** [Headers with a Reason](../../modules/m05/headers-with-a-reason/README.md) · [Documentation](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cross-Origin-Opener-Policy)

## Cache-Control: no-store

Asks every cache not to keep the answer. On a shared computer, the button "back" does not show an order after the logout.

**Form**

```http
Cache-Control: no-store
```

**Example**

```python
return pages.TemplateResponse(request, "second_factor.html", {"person": person, "secret": secret},
                              headers={"Cache-Control": "no-store"})
```

**Caution:** `no-cache` is another thing: it lets the cache keep the answer and ask before using it. A public image does not need `no-store`, and gets slower with it.

**Learn:** [Headers with a Reason](../../modules/m05/headers-with-a-reason/README.md) · [Documentation](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cache-Control)

## Strict-Transport-Security

Asks the browser to use only HTTPS with this host for a number of seconds. It is also known as HSTS.

**Form**

```http
Strict-Transport-Security: max-age=seconds
```

**Example**

```python
if os.environ.get("STOCKGATE_HTTPS") == "1":
    sent = {**HEADERS, "Strict-Transport-Security": "max-age=31536000"}
```

**Caution:** The browser remembers it, and only an answer over a working HTTPS can take it back. Begin with a short time, and add `includeSubDomains` only with the list of all subdomains.

**Learn:** [Headers with a Reason](../../modules/m05/headers-with-a-reason/README.md) · [Documentation](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Strict-Transport-Security)

---

[Guide](../../README.md) · [Reference](../README.md) · [Previous: Browser Attacks](../browser-attacks/README.md) · [Next: Cryptography Choices](../cryptography-choices/README.md)

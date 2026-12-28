# Headers with a Reason

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Choose the security headers of a service and test that every answer has them

## Prerequisites

[Pages inside Pages](../pages-inside-pages/README.md) and the file `app/headers.py`.

## Concepts

Lists of security headers are easy to find and to paste, and there are sites that give a grade for them. A pasted header that nobody understands causes two problems: it breaks something later, and someone removes them all. Give each header a reason and know its cost:

| Header | Reason in Stockgate | Cost |
|---|---|---|
| `Content-Security-Policy` | An inserted script does not run, and no other page shows the portal | Each new kind of content needs a change |
| `X-Frame-Options: DENY` | The same refusal of frames, for old browsers | One more line to keep equal to the policy |
| `X-Content-Type-Options: nosniff` | The browser does not guess that a text is really a script or a page | A script or style with the wrong type stops working |
| `Referrer-Policy: same-origin` | A site opened from an order does not learn the address of that order | Partners do not see that a visit came from the portal |
| `Cross-Origin-Resource-Policy: same-origin` | Another origin does not load a document of the portal as an image or a script | Nobody can use our images in another site |
| `Cross-Origin-Opener-Policy: same-origin` | A page that opened the portal in a new window keeps no control over that window | A login or a payment in a window of another site may stop working |
| `Cache-Control: no-store` | On a shared computer, the button "back" does not show an order after the logout | The browser asks for everything again |

One header is different: `Strict-Transport-Security`, or HSTS. It says "for this number of seconds, use only HTTPS with me". It closes the visits without encryption. But the browser **remembers** it. If your certificate breaks tomorrow, the person has no button to continue, and you cannot take the order back [without working HTTPS](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Strict-Transport-Security). Send it only when HTTPS is ready to stay, and begin with a short time.

## Examples

A header protects only the answers that have it, and people test only the good page. This test asks for six kinds of answer. Put it in `tests/test_security.py`, and add to the imports at the top what is missing: `policy`, from `app`, and `HEADERS`, from `app.headers`.

```python
def test_every_kind_of_answer_has_every_header(portal, visitor, log_in, monkeypatch):
    @portal.get("/broken")
    def broken():
        raise RuntimeError("practice")

    monkeypatch.setitem(policy.RULES, "GET /broken", policy.ANYONE)
    stranger = TestClient(portal, base_url="http://127.0.0.1", client=("192.0.2.10", 50000))
    ana = log_in("ana")
    answers = [ana.get("/orders"), ana.get("/", follow_redirects=False), visitor.get("/orders"),
               stranger.get("/orders"), visitor.get("/nothing"), visitor.get("/broken")]
    assert [answer.status_code for answer in answers] == [200, 303, 401, 403, 404, 500]
    assert "Cache-Control" in HEADERS
    for answer in answers:
        assert {name: answer.headers.get(name) for name in HEADERS} == HEADERS


def test_https_is_remembered_only_when_it_exists(visitor, monkeypatch):
    assert "strict-transport-security" not in visitor.get("/login").headers
    monkeypatch.setenv("STOCKGATE_HTTPS", "1")
    assert visitor.get("/login").headers.get("strict-transport-security") == "max-age=31536000"
```

Complete `app/headers.py`:

```python
"""What the browser may do with an answer of the portal. Each header has a reason, and every answer has them all."""
import os

HEADERS = {
    # The pages have no script, style, image or connection. A script that enters by mistake does not run.
    "Content-Security-Policy": "default-src 'none'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'",
    # The same as frame-ancestors, for old browsers.
    "X-Frame-Options": "DENY",
    # A document is what its type says, even if its content looks like a page.
    "X-Content-Type-Options": "nosniff",
    # Another site does not learn which order was open.
    "Referrer-Policy": "same-origin",
    # Another site does not load a document as an image, or keep a hold on this window.
    "Cross-Origin-Resource-Policy": "same-origin",
    "Cross-Origin-Opener-Policy": "same-origin",
    # After the logout, the button "back" does not show an order.
    "Cache-Control": "no-store",
}


def headers() -> dict[str, str]:
    if os.environ.get("STOCKGATE_HTTPS") == "1":
        return {**HEADERS, "Strict-Transport-Security": "max-age=31536000"}
    return HEADERS
```

In `app/main.py`, change the import to `from app.headers import headers`, and in the middleware use `response.headers.update(headers())`. Then check the whole module:

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py M05
```

## Expected results

Before the change, the two tests fail. After it, all of them pass, and the checker prints:

```text
3 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

Try one reason by hand: open an order, log out and press the button "back". In Chromium 159, on Linux, the order appeared again without `no-store`. With it, the browser asked the portal, and the page showed `Log in first`.

Three known headers were left out on purpose. `X-XSS-Protection` is deprecated and [could create flaws](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-XSS-Protection) in old browsers. `Permissions-Policy` limits the camera, the location and others, and these pages run no script that could ask for them. `Cross-Origin-Embedder-Policy` serves pages that need special functions of the browser.

## Common errors

Choosing `Referrer-Policy: no-referrer` "because it is stricter": the browser then sends `Origin: null` in our own forms, and the portal refuses its own login with 403. We tried it. Setting the headers in each function: the next function forgets. Setting them only in the proxy: the tests of the application do not see them, and another path to the service has none. Sending HSTS over `http`: the browser ignores it.

## Safety

Do not turn `STOCKGATE_HTTPS` on to "try" HSTS with a real domain, and never add `includeSubDomains` for a company without the list of its subdomains. A site that gives grades for headers sends requests to the address that you type: use it only with systems of yours.

## Guided activity

1. In `app/main.py`, move the function `every_answer_has_headers`, with its decorator, above `only_this_machine`. Which of the six answers lose the headers? Predict it, run the test and put the function back.
2. Another service of Nortefrio delivers the public photos of the products, which the suppliers show in their own sites. Someone copied the seven headers of Stockgate to it. Which ones break or hurt this service, and what would you send?
3. The site `https://nortefrio.example` wants HSTS for one year with `includeSubDomains`. An old printer page answers only at `http://printer.nortefrio.example`. What happens to the employees, and what plan do you propose?
4. Compare your portal with the finished stage: copy its test and look at the differences.

```bash
cp ../application-security-study-guide/stockgate/0.5/tests/test_browser.py tests/
python -m pytest -q
git diff --no-index --stat app ../application-security-study-guide/stockgate/0.5/app
```

Compare with the [answer](../answers/README.md#headers-with-a-reason).

## Summary

Choose each header by a reason, write the reason beside it and test every kind of answer, also the refusals and the errors. Treat HSTS as a promise that you cannot take back quickly. A header never repairs the code: it limits the damage when the code fails.

## Navigation

[Guide](../../../README.md) · [Previous: Pages inside Pages](../pages-inside-pages/README.md)

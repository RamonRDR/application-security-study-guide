# What the Browser Trusts

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Explain what an origin is and what the browser sends without asking

## Prerequisites

[Reviewing Access Control](../../m04/reviewing-access-control/README.md) and your folder `my-stockgate`, with the fixes of M04.

## Concepts

M04 decides what each person may do. The portal, however, never sees a person. It sees a browser, and the browser of Ana has other pages open at the same time. One of them may be hostile. What can it do to Stockgate?

The browser separates pages by **origin**: the scheme, the host and the port, together. `http://127.0.0.1:8000` and `http://127.0.0.1:9000` are two origins. A page reads freely what belongs to its own origin. It cannot read the answers of another one, unless the other one allows it. This is the same-origin policy.

Cookies use a larger group, the **[site](https://developer.mozilla.org/en-US/docs/Glossary/Site)**: the scheme and the domain that someone registered, such as `nortefrio.example`. The port and the subdomain do not count. `SameSite` compares sites, not origins.

| A page of another origin | Can it? |
|---|---|
| Send a request to the portal: a link, a form, an image, a script that calls `fetch` | Yes |
| Make the browser add the cookie of Ana to it | It depends on `SameSite` and on the kind of request |
| Read the answer | No, unless the portal allows it |

Read the first and the last lines together: **the other page may act without seeing.** For a theft of data, the browser helps you. For a change of data, sending is already enough. And nobody asks Ana: the browser adds the cookie by itself.

## Examples

You will be the other site. Create the folder `other-site`, beside `my-stockgate`. In `my-stockgate`:

```bash
cp -r ../application-security-study-guide/practice/m05/what-the-browser-trusts ../other-site
python -m app
```

In a second terminal, also in `my-stockgate`, start the other site:

```bash
python -m http.server 9000 --bind 127.0.0.1 --directory ../other-site
```

This page has a link to the portal and a button. The important part of the button is one request, which asks the browser to include cookies:

```text
fetch("http://127.0.0.1:8000/orders", {credentials: "include"})
```

Log in to the portal as `ana`, at `http://127.0.0.1:8000`. Then open the other site by its two names, `http://127.0.0.1:9000` and `http://localhost:9000`. In each one, press the button, look at the last line of the terminal of the portal, and then follow the link.

## Expected results

We did it in Chromium 159, on Linux:

| The other site | What its page sees | What the portal answered to the button | The link |
|---|---|---|---|
| `127.0.0.1:9000`: another origin, same site | `TypeError: Failed to fetch` | 200, with the orders of Ana | Opens the orders |
| `localhost:9000`: another origin, another site | `TypeError: Failed to fetch` | 401, because the cookie did not travel | Opens the orders |

The page sees the same error twice, and the portal saw two different stories. In the first one, it recognized Ana, did the work and sent the orders. Only then did the browser refuse to show them to the page. `SameSite=Lax` stopped the cookie in the second one, and let it go with the link, because a link opens the portal in front of the person.

## Common errors

Reading "Failed to fetch" as "the request did not arrive": look at the server before you say so. Treating two ports as two sites: cookies [do not separate ports](https://datatracker.ietf.org/doc/html/rfc6265#section-8.5), so the other server of your machine even receives the cookie of the portal. Trusting every subdomain: a forgotten blog at `blog.nortefrio.example` is the same site as the portal. Opening the portal as `localhost:8000` in this exercise: that is another host, with another cookie.

## Safety

Both servers listen only on `127.0.0.1`. The second one shows every file of its folder, so keep nothing else in `other-site`, and never start it in your personal folder. Stop both with Ctrl+C when you finish.

## Guided activity

1. Compare each address with `https://app.nortefrio.example/orders`. Is it the same origin? Is it the same site? (a) `https://app.nortefrio.example/mail`; (b) `http://app.nortefrio.example/orders`; (c) `https://app.nortefrio.example:8443/`; (d) `https://help.nortefrio.example/`; (e) `https://nortefrio.example.other-site.example/`.
2. Predict what the button and the link do, from each of the two names, if the cookie has `SameSite=Strict`. Then change `samesite` in `app/sessions.py`, log in again and check. Undo the change.
3. A page of another origin cannot read the orders. Name two things that it could still cause in the portal of today, if Ana or Carla visits it.

Compare with the [answer](../answers/README.md#what-the-browser-trusts).

## Summary

The origin is scheme, host and port, and it decides who reads. The site is wider, and it decides when `SameSite` cookies travel. Another page can always send, and the browser may add the cookie without asking anyone. The next lessons close, one by one, the paths that remain.

## Navigation

[Guide](../../../README.md) · [Next: Scripts in a Comment](../scripts-in-a-comment/README.md)

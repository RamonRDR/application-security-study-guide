# CORS without Holes

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Find the CORS settings that open private data to any site

## Prerequisites

[Forms from Another Site](../forms-from-another-site/README.md). How a preflight works is not taught here. For a review, see [CORS](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m05/cors/README.md).

## Concepts

In the first lesson, the browser refused to show the orders to another origin. CORS is how a server says "this origin may read". Many people meet it as a red message in the console and look for the line that makes the message disappear. That line opens the door.

Remember two things. CORS never adds protection: it only removes a part of the one that the browser already gives. And **a service that no other origin needs has the safest setting: none.** Stockgate is like that. Its pages come from the same origin, and its two partners are programs, which do not obey CORS.

When another origin must read private data with a cookie, the answer needs `Access-Control-Allow-Credentials: true` and the exact origin in `Access-Control-Allow-Origin`. The browser [refuses the sign `*`](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS) here. So services calculate the origin from the request, and make four classic mistakes:

- **Repeating any origin.** It is the `*` that the browser refused, written by hand.
- **Accepting `null`.** It looks like "nobody". A page opened from a file, or inside a closed frame, has this origin, and anyone can create one.
- **Comparing the end of the name.** Anyone can register a name that ends in the same letters.
- **Comparing the beginning.** Your name can be the beginning of a name of someone else.

## Examples

The portal has nothing to fix, so this lesson has a small service of prices. In `my-stockgate`:

```bash
cp -r ../application-security-study-guide/practice/m05/cors-without-holes ../cors
cd ../cors
python server.py
```

Open `http://127.0.0.1:9100` twice. The first visit gives you a cookie, and the second one shows a private price. Now start the other site at port 9000 as before, open `http://127.0.0.1:9000`, press F12 and ask for the price from its console:

```text
await (await fetch("http://127.0.0.1:9100/", {credentials: "include"})).text()
```

Then stop the service, start it with the first rule of `rules.py`, and ask again:

```bash
python server.py A
```

## Expected results

This is what the page of the other origin received in Chromium 159, on Linux:

| Service | Result in the console of port 9000 |
|---|---|
| Without CORS | `TypeError: Failed to fetch` |
| Rule A | `{"price": 3500}` |

In both cases the terminal of the service shows the request, and the price was sent. Only the header decides who reads it. From `localhost:9000`, rule A shows `Load this page again`: the origin is allowed there too, but `SameSite=Lax` kept the cookie at home. Many services need `SameSite=None` to work with another site, and then nothing else holds the door.

## Common errors

Using CORS against CSRF: a form is sent without asking CORS anything. Testing with `curl` and concluding that the service is open: only browsers apply this rule. Thinking that `*` is always wrong: for public data without cookies, it is the right answer. It is wrong for a service inside the company without a login, because the browser of an employee can reach it. Forgetting `Vary: Origin` when the answer depends on the origin: a cache gives one origin the answer of another.

## Safety

The service has one invented price and listens on `127.0.0.1`. The names that end in `.example` are reserved for texts like this one and belong to nobody. Do not send invented origins to a real service to see what it answers, unless you have permission to test it.

## Guided activity

1. Only `https://app.nortefrio.example` should read the prices. Read rules A to D in `rules.py`. For each one, write an origin of an attacker that it accepts, or say that there is none. Then run `python try_origins.py`, where `R` means that the page may read.
2. Write `rule_e`, and run the program again. Only the first line of column E may have an `R`.
3. Review these two settings of a FastAPI service that uses cookies. Which origins may read its private answers? Write a better one.

```python
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True)
app.add_middleware(CORSMiddleware, allow_origin_regex=r"https://.*nortefrio.example", allow_credentials=True)
```

Compare with the [answer](../answers/README.md#cors-without-holes).

## Summary

CORS opens, it never closes. If no other origin needs your service, send nothing. If one does, compare the whole origin with a short list, never `null`, and give credentials only to that list. And remember that the request arrives in any case.

## Navigation

[Guide](../../../README.md) · [Previous: Forms from Another Site](../forms-from-another-site/README.md) · [Next: Pages inside Pages](../pages-inside-pages/README.md)

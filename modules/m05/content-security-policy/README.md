# Content Security Policy

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Write a policy that stops a script even when the escaping fails

## Prerequisites

[Scripts in a Comment](../scripts-in-a-comment/README.md), with the comments already escaped, and the folder `other-site`.

## Concepts

The escape works in every line of every template, until someone writes `safe` in a hurry. A second defense should not depend on that line. The portal knows something that the browser does not: its pages have no script at all. If the portal says so in a header, the browser can refuse any script that appears.

That header is `Content-Security-Policy`. Each part, called a directive, answers one question:

| Directive | What it says |
|---|---|
| `default-src 'none'` | Load and run nothing: no script, style, image, font or connection. It is the answer for each kind that has no directive of its own |
| `form-action 'self'` | Forms go only to the portal. `default-src` does not cover this |
| `base-uri 'none'` | No tag changes the start of the relative addresses. `default-src` does not cover this either |

Start from "nothing" and open what the pages need. A page that needs a script of its own has two honest options: a file, allowed by `script-src 'self'`, or a **nonce**. A nonce is a random value, new in each answer, written in the policy and in the good script. A script that a visitor inserted does not know it. `'unsafe-inline'` allows every script inside the page, and so gives up the defense.

The cost is work. Each new image or script of another place asks for a change in the policy, and an old system breaks on the first day. [MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP) has the whole list, and the activity shows how to begin without breaking anything.

## Examples

First the proof, in `tests/test_security.py`:

```python
def test_every_answer_has_the_policy(visitor, log_in):
    for answer in (visitor.get("/login"), visitor.get("/orders"), log_in("ana").get("/orders/1")):
        assert "default-src 'none'" in answer.headers.get("content-security-policy", "")
```

Create `app/headers.py`:

```python
"""What the browser may do with an answer of the portal."""

HEADERS = {
    # The pages have no script, style, image or connection. A script that enters by mistake does not run.
    "Content-Security-Policy": "default-src 'none'; form-action 'self'; base-uri 'none'",
}
```

In `app/main.py`, import it and add this middleware in `create_app`, after the function `only_this_machine`:

```python
from app.headers import HEADERS


    # The last one added is the first one to run, so it also sees the refusals and the errors above.
    @app.middleware("http")
    async def every_answer_has_headers(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        response = await call_next(request)
        response.headers.update(HEADERS)
        return response
```

The tests pass, but they only prove that the header exists. To prove that it protects, break the first defense **for a moment**: put `|safe` back after `comment.text`, start the portal, open order 1 as Ana and look at the comment of the last lesson. If you deleted `data`, send it again. Press F12 and read the console.

## Expected results

The title does not change. Chromium 159, on Linux, says why. We shortened the message:

```text
Executing inline event handler violates the following Content Security Policy directive 'default-src 'none''.
[...] The action has been blocked.
```

The flaw of the last lesson is open at this moment, and it does not run. Now take `|safe` out again and run the tests. Keep both defenses: the policy is the net under the escape, and not a replacement.

You may also notice that `fetch("/orders")`, typed in the console of the portal as in M03, now fails with a message about `connect-src`. The page may not connect to anything, not even to the portal.

## Common errors

Adding `'unsafe-inline'` because one script stopped: the inserted scripts come back too. A fixed nonce, written in the template: the attacker copies it from the page. Allowing a whole host of public files: anyone may have a file there that helps. Writing `none` without the single quotes: it becomes the name of a host. Forgetting to remove `|safe` after the experiment: the test of the last lesson catches it.

## Safety

Open the first defense only in your copy, and only during the experiment. In a team, a policy that is too strict stops people from working, and they turn it off. Begin by watching, as in the activity.

## Guided activity

1. With `|safe` in the template, imagine each of these comments, one at a time. Does the policy stop it? (a) `<b>bold</b>`; (b) an image of `http://127.0.0.1:9000`; (c) a false form, "type your password again", that sends to `http://127.0.0.1:9000`; (d) a link with the text "Continue" to that same address. Try two of them, and then remove `|safe`.
2. Copy the small page to a folder of your own, start it and open `http://127.0.0.1:9100`. Two scripts run, and only one is yours. Change the function `answer` in `page.py`, so that only the script of the page runs:

```bash
cp -r ../application-security-study-guide/practice/m05/content-security-policy ../policy
cd ../policy
python page.py
```

3. Stop it and start it with `python page.py report`. The name of the header becomes `Content-Security-Policy-Report-Only`. What does the page do now, and what appears in the terminal? Use this to write a plan, in four steps, for a shop with 200 old pages.

Compare with the [answer](../answers/README.md#content-security-policy).

## Summary

The policy tells the browser what the pages really use, and everything else is refused. Start from `'none'`, open little, use a nonce for a script inside the page and watch before you block. It stops the script when the escape fails. It does not stop a false text or a link.

## Navigation

[Guide](../../../README.md) · [Previous: Scripts in a Comment](../scripts-in-a-comment/README.md) · [Next: Forms from Another Site](../forms-from-another-site/README.md)

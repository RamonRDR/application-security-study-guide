# Scripts in a Comment

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Prove stored XSS and escape each value for the place where it appears

## Prerequisites

[What the Browser Trusts](../what-the-browser-trusts/README.md).

## Concepts

The browser protects the portal from other origins. It cannot protect the portal from its own pages. If Bruno manages to put a script inside the page of an order, the browser sees a script of Stockgate. It runs with the session of whoever is reading, and it can do whatever that person can. When the reader is Carla, it can approve a price.

This is XSS, cross-site scripting. Here it is **stored**: the text waits in the database, and every reader receives it. It is the cause of M02 again. A text of a visitor enters the language of an interpreter, and now the interpreter is the browser.

The defense is to **escape**: to write the characters in a form that the browser shows and does not obey. For a text between tags, `&lt;` appears on the screen as a less-than sign and never starts a tag. But a page has several languages, and each place needs its own form:

| Place | What protects it |
|---|---|
| Text between tags | HTML escape, which Jinja2 does by itself in the portal |
| Value of an attribute | HTML escape **and** quotes around the value. Without quotes, a space ends it |
| Address in `href` | Accept only `http` and `https`, and then escape. An address that starts with `javascript:` is a program without any special character |
| Value inside a script | A JSON text, with the less-than sign written as a code. HTML escape does not work here |

Escape when the page is written, and not when the comment is saved. The database keeps what the person typed, and only the page knows the place.

## Examples

Log in as `ana`, open order 1 and send this comment. It is harmless: the image does not exist, so the browser runs `onerror`, which only changes the title of the tab to a sum.

```html
<img src="x" onerror="document.title = 111 * 111">
```

Now the proof as a test, in `tests/test_security.py`. It does not need a script. If a tag enters, a script enters too:

```python
def test_a_comment_is_only_text(log_in):
    page = log_in("ana").post("/orders/1/comments", data={"text": "<b>bold</b> & more"}).text
    assert "<b>bold</b>" not in page
    assert "&lt;b&gt;bold&lt;/b&gt; &amp; more" in page
```

The cause is one word in `app/templates/order.html`. Jinja2 escapes every value of this page, and `safe` tells it not to. Delete the line of the mark and change the list:

```html
<ul>{% for comment in comments %}<li>{{ comment.author }}: {{ comment.text }}</li>{% endfor %}</ul>
```

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py script-in-a-comment
```

## Expected results

Before the fix, the title of the tab becomes `12321`, and the test shows the tag inside the page, shortened here:

```text
E       assert '<b>bold</b>' not in '<!doctype h...dy>\n</html>'
```

After it, start the portal again. The old comment is still in the database, and now it is only a strange text on the screen. You did not need to clean the data. We saw both in Chromium 159, on Linux. The tests pass, and the checker prints:

```text
1 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

## Common errors

Removing the word `script` from the comments: the image above does not have it, and an honest text loses a word. Refusing every less-than sign: `boxes < 5 kg` is a good comment, and the old comments continue to run. Escaping when you save: the page escapes again and shows `&lt;` to the reader. Using `safe` to fix that: the flaw is back. Trusting that `HttpOnly` is enough: the script does not need to read the cookie, because it already acts inside the page.

## Safety

A sum in a title proves the flaw completely. A proof never needs to read a cookie or to call another address. In a system that is not yours, even a harmless stored text appears to real people, so it also needs permission and a plan to remove it.

## Guided activity

1. Copy the exercise, in the folder that contains `application-security-study-guide`:

```bash
cp -r application-security-study-guide/practice/m05/scripts-in-a-comment labels
cd labels
python try_label.py
```

The function `label`, in `label.py`, writes four texts of a supplier in four places. Before you run it, say what each place needs. Then repair `label` until the nine lines end in `ok`. The reader must still see each text as it was typed. Do not open `fixed.py` before you finish.

2. Nortefrio wants bold text in the comments, and a colleague proposes to put `safe` back. Propose two other ways.
3. Write a test that fails if anyone uses `safe` in a template of the portal again.

Compare with the [answer](../answers/README.md#scripts-in-a-comment).

## Summary

A text of a visitor becomes a script when the page writes it as part of its own language. Escape it at the moment of writing, in the form of the place: text, attribute, address or script. Let the template do it, and treat each `safe` as a question.

## Navigation

[Guide](../../../README.md) · [Previous: What the Browser Trusts](../what-the-browser-trusts/README.md) · [Next: Content Security Policy](../content-security-policy/README.md)

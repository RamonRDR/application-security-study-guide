# Receiving Files

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Accept documents by content and size, and never open them as pages

## Prerequisites

[Keeping Less Personal Data](../../m06/keeping-less-personal-data/README.md) and your folder `my-stockgate`, with the fixes of M06. Do **not** delete the folder `data` in this module. Optional: [forms and multipart](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m03/forms-and-multipart/README.md) in the HTTP guide.

## Concepts

The portal expects an invoice, and accepts anything. Ana sends a page, `invoice.html`. Carla clicks on it, and the browser shows it at the address of the portal. The policy of M05 stops its scripts, but not its text: "Your session ended. Call 555-0666". Carla has no reason to doubt it.

Who says what a file is? There are three voices, and the visitor writes all of them:

- **The type**, in the header `Content-Type` of the form. It is a text that any program can change, so we do not even read it.
- **The end of the name.** It decides which program opens the file on the computer of Carla.
- **The first bytes.** A PDF begins with `%PDF-`. They are harder to get wrong by accident, and easy to write on purpose.

So we accept a short list of kinds, and ask the first bytes and the end of the name to agree. That is for who sends. For who reads, there is another defense, which works even when the first one fails: the answer says [`Content-Disposition: attachment`](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Disposition), and the browser saves the file and does not show it as a page. With `nosniff`, of M05, it also does not guess another type.

A disk is finite too. We limit the size, the number of documents of an order, and one name to one document, so nobody replaces an invoice in silence.

## Examples

Create a file `page.html` with this line, start the portal, send it as `ana` in order 1 and click on its name. Send also any small PDF of yours that has nothing private. The next lesson uses both:

```html
<h1>Your session ended</h1><p>Call 555-0666</p>
```

The proof, in `tests/test_security.py`:

```python
PDF = b"%PDF-1.7 practice"
PAGE = b"<h1>Your session ended</h1>"


def send(person, name, content=PDF):
    return person.post("/orders/1/documents", files={"document": (name, content)}).status_code


@pytest.mark.parametrize("name, content, status", [
    ("invoice.pdf", PDF, 200), ("photo.PNG", b"\x89PNG\r\n\x1a\n practice", 200),
    ("page.html", PAGE, 415), ("invoice.pdf", PAGE, 415), ("page.html", PDF, 415),
])
def test_the_content_and_the_name_decide(log_in, name, content, status):
    assert send(log_in("ana"), name, content) == status


def test_a_document_is_a_file_to_save(log_in):
    ana = log_in("ana")
    send(ana, "invoice.pdf")
    headers = ana.get("/orders/1/document", params={"name": "invoice.pdf"}).headers
    assert headers.get("content-disposition") == 'attachment; filename="invoice.pdf"'
```

Create `app/documents.py`:

```python
"""Documents: checked by their content, and always sent as a file to save."""
import re
from pathlib import Path

from fastapi import HTTPException

LARGEST = 5 * 1024 * 1024
MOST = 20
# How each kind begins, and the ends that its name may have.
KINDS = {
    "application/pdf": (b"%PDF-", (".pdf",)),
    "image/png": (b"\x89PNG\r\n\x1a\n", (".png",)),
    "image/jpeg": (b"\xff\xd8\xff", (".jpg", ".jpeg")),
}
# A document of an earlier stage may be of any kind. This one says only "bytes".
UNKNOWN = "application/octet-stream"


def shown_name(filename: str) -> str:
    """The name that people see, without folders and Windows drives."""
    name = re.split(r"[/\\:]", filename)[-1].strip()
    if not 1 <= len(name) <= 100 or not name.isprintable():
        raise HTTPException(422, "The name of the document needs 1 to 100 common characters")
    return name


def kind_of(content: bytes, name: str) -> str | None:
    """The content decides. The type that the browser sent is not even read, because the visitor writes it."""
    for kind, (start, ends) in KINDS.items():
        if content.startswith(start) and name.lower().endswith(ends):
            return kind
    return None


def save(folder: Path, filename: str, content: bytes) -> None:
    name = shown_name(filename)
    if len(content) > LARGEST:
        raise HTTPException(413, "The document is larger than 5 MB")
    if kind_of(content, name) is None:
        raise HTTPException(415, "Send a PDF, PNG or JPEG file, with the right end in its name")
    found = [path.name for path in folder.iterdir()]
    if len(found) >= MOST:
        raise HTTPException(409, f"This order already has {MOST} documents")
    if name in found:
        raise HTTPException(409, "This order already has a document with this name")
    (folder / name).write_bytes(content)
```

In `app/orders.py`, add `from app import documents` and delete `import re` and the function `only_name`. In `add_document`, the lines after `folder.mkdir(exist_ok=True)` become:

```python
    # One byte more than the limit is enough to know that it is too large.
    content = document.file.read(documents.LARGEST + 1)
    documents.save(folder, document.filename or "", content)
    return go_to(f"/orders/{order_id}")
```

And the last line of `read_document`:

```python
    # `filename` makes it an attachment: the browser saves the file, and never opens it as a page of the portal.
    return FileResponse(path, media_type=documents.UNKNOWN, filename=path.name)
```

Some older tests send a text, `note.txt`, and the portal is right to refuse it now. In `tests/test_access.py`, `tests/test_browser.py` and `tests/test_security.py`, replace `note.txt` with `note.pdf`, `name.txt` with `name.pdf`, and `b"practice"` with `b"%PDF-1.7 practice"`. In `tests/test_portal.py`, delete `test_a_document_stays_in_its_folder` and `test_a_name_never_leaves_the_folder_on_windows`, with the imports of `only_name` and `PureWindowsPath`. They describe a function that is gone, and the next lesson writes a stronger test in their place.

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py page-sent-as-a-document
```

## Expected results

Before the fix, four tests fail. Two of the reasons:

```text
E       AssertionError: assert 200 == 415
E       assert None == 'attachment; filename="invoice.pdf"'
```

After it, all pass, and the checker prints:

```text
1 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

Click on the old `page.html` again. It is still there, but now the browser saves it. The commands of this module were run on Linux.

## Common errors

Refusing only `.html`: a drawing `.svg` is also a page, and the list of bad ends never finishes. Believing `document.content_type`: the visitor wrote it. Reading the whole file and measuring it later: the memory was already used. Looking only at the first bytes: a file can begin as a PDF and be called `invoice.html`.

## Safety

Use only harmless files in the practice, such as this page. Do not download a real malicious document "to test": it can attack your own computer when you open it.

## Guided activity

1. Write a test for the limits: a document with one byte too many receives 413, a repeated name receives 409, and so does one document more than the maximum. Use `monkeypatch` to make the limits small.
2. A file begins with `%PDF-`, is called `invoice.pdf` and contains something that attacks an old PDF reader. Does it pass? Who is in danger, and what would you propose to Nortefrio?
3. The suppliers ask to send their prices in CSV. A CSV has no first bytes of its own. Decide how the portal should receive it.

Compare with the [answer](../answers/README.md#receiving-files).

## Summary

Accept a short list of kinds, check the content and the name together, and limit size and number. Then send every document as a file to save. The two defenses do not depend on each other, and neither one says that a file is harmless.

## Navigation

[Guide](../../../README.md) · [Next: Paths That Escape](../paths-that-escape/README.md)

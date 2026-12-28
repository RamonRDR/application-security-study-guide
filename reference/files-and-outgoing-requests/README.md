# Files and Outgoing Requests

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

What to check in a file, a path, an archive, an address or a notice that came from outside.

## File Type Check

Accepts a document by its first bytes and the end of its name together, and ignores the type that the browser sent.

**Form**

```python
KINDS = {"type to answer": (b"first bytes", (".end", ".other-end"))}
```

**Example**

```python
def kind_of(content: bytes, name: str) -> str | None:
    """The content decides. The type that the browser sent is not even read, because the visitor writes it."""
    for kind, (start, ends) in KINDS.items():
        if content.startswith(start) and name.lower().endswith(ends):
            return kind
    return None
```

**Caution:** A file that begins right can still harm the program that opens it. This check does not replace a scanner or a conversion.

**Learn:** [Receiving Files](../../modules/m07/receiving-files/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)

## Content-Disposition: attachment

Asks the browser to save a document and not to open it as a page of your origin.

**Form**

```http
Content-Disposition: attachment; filename="name.pdf"
```

**Example**

```python
# `filename` makes it an attachment: the browser saves the file, and never opens it as a page of the portal.
return FileResponse(path, media_type=kind, filename=name)
```

**Caution:** Send `X-Content-Type-Options: nosniff` too. Do not write this header by joining texts with a name of a visitor: let the framework do it.

**Learn:** [Receiving Files](../../modules/m07/receiving-files/README.md) · [Documentation](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Disposition)

## Path Containment

Checks that a path built with a text from outside is still inside its folder, after `..`, links and whole paths are resolved.

**Form**

```python
path = (folder / name).resolve()
if not path.is_relative_to(folder.resolve()):
    raise ValueError("outside the folder")
```

**Example**

```python
identifier = secrets.token_hex(16)
db.execute("INSERT INTO documents (id, order_id, name, kind) VALUES (?, ?, ?, ?)",
           (identifier, order_id, name, kind))
(folder / "documents" / identifier).write_bytes(content)
```

**Caution:** Removing `..` from the text fails, and `is_relative_to` without `resolve` only compares texts. The example is stronger: the name of the visitor never becomes a path.

**Learn:** [Paths That Escape](../../modules/m07/paths-that-escape/README.md) · [Documentation](https://docs.python.org/3/library/pathlib.html)

## ZIP Inspection

Looks at the number, the size and the paths of the files in an archive before it extracts any of them.

**Form**

```python
with zipfile.ZipFile(path) as archive:
    entries = archive.infolist()
```

**Example**

```python
if len(entries) > MOST or sum(entry.file_size for entry in entries) > LARGEST:
    raise ValueError("too many files, or too large")
with archive.open(entries[0]) as file:
    content = file.read(LARGEST + 1)  # count the real bytes too
```

**Caution:** `file_size` is what the archive says about itself, so also limit the bytes that you really read. If your service does not need archives, refuse them, as Stockgate does.

**Learn:** [Archives and Their Contents](../../modules/m07/archives-and-their-contents/README.md) · [Documentation](https://docs.python.org/3/library/zipfile.html)

## SSRF Allowlist

Calls only the origins that are in the settings. Without it, a visitor makes your server call addresses inside your network.

**Form**

```text
scheme, host and port, compared whole with a list; no redirect; a limit of time and size
```

**Example**

```python
if origin not in carriers():
    raise Refused("This is not the address of a known carrier")
```

**Caution:** A list of bad addresses fails: the same machine has many names and numbers. A redirect of a good address can lead inside, so do not follow it.

**Learn:** [A Safe Outgoing Client](../../modules/m07/a-safe-outgoing-client/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)

## Resolved Address Check

Checks the number behind a name and connects to that same number, because the owner of the name can change where it leads.

**Form**

```python
ip_address(number).is_global
```

**Example**

```python
found = [str(entry[4][0]) for entry in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)]
if not found or not all(ip_address(number).is_global for number in found):
    raise Refused("The carrier has an address that the portal does not call")
```

**Caution:** Checking the name and then giving the name to the client asks twice, and the second answer can be another. Connect to the checked number, and keep the name for the certificate.

**Learn:** [A Safe Outgoing Client](../../modules/m07/a-safe-outgoing-client/README.md) · [Documentation](https://docs.python.org/3/library/ipaddress.html)

## Webhook Signature

Proves that a notice came from the partner: an HMAC of the identifier, the time and the exact bytes of the body.

**Form**

```http
webhook-id: identifier of the notice
webhook-timestamp: seconds since 1970
webhook-signature: v1,base64 of the HMAC
```

**Example**

```python
def sign(key: str, notice: str, moment: str, body: bytes) -> str:
    text = f"{notice}.{moment}.".encode() + body
    return "v1," + base64.b64encode(hmac.digest(key.encode(), text, "sha256")).decode()
```

**Caution:** Check it before you parse the body. Refuse an old time and an identifier that you already saw, or a copy of a good notice works again. It proves who sent it, and not that the content is right.

**Learn:** [Signed Webhooks](../../modules/m07/signed-webhooks/README.md) · [Documentation](https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md)

## Concurrency Limit

Gives a few places to expensive work, so that some requests cannot stop the service for everyone. Who finds no place receives 503.

**Form**

```http
HTTP/1.1 503 Service Unavailable
Retry-After: 5
```

**Example**

```python
# Each password costs 16 MB of memory and a processor. Each call to a carrier can hold a thread for seconds.
PASSWORDS = Turns(places=4, seconds=5)
OUTGOING = Turns(places=4, seconds=1)
```

**Caution:** Measure first which request costs the most. A limit in the program does not stop a flood of requests: that needs another one in front of it. Limit the size of the body too.

**Learn:** [Limits on Expensive Work](../../modules/m07/limits-on-expensive-work/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Denial_of_Service_Cheat_Sheet.html)

---

[Guide](../../README.md) · [Reference](../README.md) · [Previous: Cryptography Choices](../cryptography-choices/README.md) · [Next: Dependencies and Tools](../dependencies-and-tools/README.md)

# Addresses from Visitors

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Prove an SSRF and see why refusing a list of bad addresses is not enough

## Prerequisites

[Archives and Their Contents](../archives-and-their-contents/README.md). Go back to `my-stockgate` for the first example.

## Concepts

The page of an order has a field "Address of the carrier". The portal opens that address and shows the text. In M01 you saw the problem: the person chooses the address, and the **server** goes there. The server can reach places that the person cannot: other programs of the same machine, the internal network, and, in many clouds, the address `169.254.169.254`, which may give credentials of the machine. This is SSRF, server-side request forgery.

The first idea of many teams is a list of bad addresses: refuse `127.0.0.1`, `10.` and `192.168.`. It fails for four reasons:

- **One place has many names.** `localhost` is the same machine, and so is `2130706433`, the same number written without dots.
- **A name leads where its owner wants.** Anyone can buy a domain and point it to `127.0.0.1`.
- **A good address can answer "go there".** The client follows the redirect, and nobody checks the second address.
- **The answer can change.** The name gives a public number when you check, and an internal one a moment later, when you call.

## Examples

First, the proof in your portal. Beside `my-stockgate`, create a folder `my-internal`, with a file `note.txt` that has the text `for the staff only`. In another terminal, enter this folder and start a small server of your own, which only this machine should reach:

```bash
python -m http.server 9000 --bind 127.0.0.1
```

Start the portal, open order 1 as `ana`, and put each address in the field:

```text
http://127.0.0.1:9000/note.txt
http://localhost:9000/note.txt
http://2130706433:9000/note.txt
```

Now the filter. Copy the practice, from the folder that contains `application-security-study-guide`:

```bash
cp -r application-security-study-guide/practice/m07/addresses-from-visitors my-filter
cd my-filter
python try_addresses.py
```

The program starts two servers on `127.0.0.1`: INSIDE, which nobody should reach, and OUTSIDE, which plays the carrier. The names `carrier.example`, `inside.example` and `changing.example` exist only in the program, and no call leaves your machine. This is the filter:

```python
FORBIDDEN = ("127.0.0.1", "10.", "192.168.", "169.254.")


def allowed(address):
    """The first idea of many teams: a list of bad texts."""
    return not any(text in address for text in FORBIDDEN)
```

In the list `ADDRESSES`, add `http://localhost:INSIDE/`, `http://2130706433:INSIDE/` and `http://inside.example:INSIDE/`, and run it again.

## Expected results

In the portal, the three addresses show `for the staff only`. The log of your small server has the three visits, and they came from the portal, not from the browser. On Windows, the third one may not answer, because the system does not read a whole number as an address. Try `http://LOCALHOST:9000/note.txt` there: another text, and the same place. The filter refuses only the address that it knows:

```text
http://carrier.example:OUTSIDE/        the page of the carrier
http://127.0.0.1:INSIDE/               refused by the filter
http://localhost:INSIDE/               INSIDE: only for this machine
http://2130706433:INSIDE/              INSIDE: only for this machine
http://inside.example:INSIDE/          INSIDE: only for this machine
```

## Common errors

Adding `localhost` and the number to the list: the third address still passes, and the next one is always missing. Refusing only what "looks internal" in the text: the text is not the destination. Showing a different error for a closed port: it tells the attacker which programs exist, even without any content. "Address already in use": another program uses port 9000, so choose another one.

## Safety

Use only the servers that you started. Do not try `169.254.169.254` or addresses of your network from a real service: the request is real, and the answer may have real credentials. Stop your small server when you finish, with Ctrl+C.

## Guided activity

1. Write a better `allowed`: find the numbers behind the name with `socket.getaddrinfo`, and accept only if all of them have `is_global` in `ipaddress`. Which of the five addresses pass now?
2. Defeat your new filter in two ways. OUTSIDE has a page `/moved`, and `changing.example` gives another number at each question. Say what kind of mistake each one shows.
3. In the portal, put `file://` and the whole path of your `note.txt` in the field, such as `file:///home/you/my-internal/note.txt`. Predict the result. What does it say about the function `tracking`?

Compare with the [answer](../answers/README.md#addresses-from-visitors).

## Summary

When a visitor chooses an address, your server goes there with its own access. A list of bad addresses loses, because names, numbers, redirects and time offer more ways than any list has. The next lesson turns the question around: which addresses does the portal need?

## Navigation

[Guide](../../../README.md) · [Previous: Archives and Their Contents](../archives-and-their-contents/README.md) · [Next: A Safe Outgoing Client](../a-safe-outgoing-client/README.md)

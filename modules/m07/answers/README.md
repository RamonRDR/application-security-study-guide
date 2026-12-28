# M07: Answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Receiving Files

1. One solution. It needs `from app import documents` at the top:

```python
def test_the_size_and_the_number_have_limits(log_in, monkeypatch):
    ana = log_in("ana")
    monkeypatch.setattr(documents, "LARGEST", len(PDF))
    monkeypatch.setattr(documents, "MOST", 2)
    assert send(ana, "large.pdf", PDF + b"!") == 413
    assert [send(ana, name) for name in ("a.pdf", "a.pdf", "b.pdf", "c.pdf")] == [200, 409, 200, 409]
```

2. It passes. The portal checks how the file begins, and does not understand the rest. The server is safe, because it never opens the file. In danger is who opens it: Carla. Some proposals: keep the PDF readers updated; scan each document before another person can read it, knowing that a scanner finds mostly what is already known; or convert the document to images in an isolated service and show only those. The [OWASP File Upload Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) describes these layers. A good answer says that it passes, names the reader as the victim and gives the limit of its proposal. Stockgate does none of this, and its team should know.

3. An example: do not keep the file. The portal reads the CSV at once, with a limit of size and of lines, validates each line as it does with a form (an order of this company, still open, with a possible price) and saves only the prices. If one line is wrong, it refuses all of them and says which one. The text never becomes a document that someone opens. A good answer notices that a CSV is data to validate, and not something to store and show. If the team also exports CSV one day, a cell that begins with `=` may run as a formula in the spreadsheet of the reader.

[Back to the lesson](../receiving-files/README.md)

## Paths That Escape

1. `../10/contract.pdf` ends in `documents/10/contract.pdf`, and this text begins with `documents/1`. Whoever may open order 1 reads the documents of orders 10 to 19, and 100 to 199, of any company. With four orders nobody notices, and with the tenth the flaw appears. `is_relative_to` compares whole parts of the path, so 1 and 10 are different.

2. First the row, then the file. With a full disk, writing the file fails, the request ends in an error, and the row is never saved. Perhaps a part of a file stays, with a name that nobody uses. With the opposite order, a complete file may stay without a row, which is also only lost space. What must not exist is a row without its file, because a person would click on it. That is why the commit comes last. A good answer looks for what the person sees after the failure. A program could look, once a day, for files without a row.

3. No. It is the question of M04 again. The identifier is hard to guess, and it can still leave in a message, in a log or in the history of a browser. The random name protects the disk, and `mine.find` protects the order. Keep both.

[Back to the lesson](../paths-that-escape/README.md)

## Archives and Their Contents

1. The names are `invoice.pdf` and `Invoice.pdf`. A Windows folder normally treats them as the same name, so the second one takes the place of the first, and the person sees another price. The reviewer who read the first file approved something that is no longer there. One solution, at the beginning of `check_list`:

```python
    names = [entry.filename.lower() for entry in entries]
    if len(set(names)) != len(names):
        raise Refused("the same name twice")
```

```text
good.zip     2 file(s) read
twice.zip    refused: the same name twice
```

2. `shown_name` and `kind_of`, and then `keep`, which gives the random name. In fact, calling `save` for each file does all of it, and applies the size of one document. `MOST` also counts: an archive with 15 files does not enter an order that already has 10. A good answer uses the same functions as the common upload. A second path with its own rules is a second place to forget one.

3. An example. Option A: the form accepts several files at once, and each one passes through `save`. The cost is a small change in the page, and Bruno has to extract his ZIP. Option B: the portal opens the ZIP, with the limits of this lesson. The cost is more code to test and to keep, for each format that someone asks for later. We recommend A, because it gives Bruno what he needs, which is to send many files, and it opens no new door. A good answer finds the need behind the request, and does not promise that B is impossible.

[Back to the lesson](../archives-and-their-contents/README.md)

## Addresses from Visitors

1. One solution:

```python
def allowed(address):
    """Look at the number behind the name, and accept only the public internet."""
    parts = urlsplit(address)
    found = socket.getaddrinfo(parts.hostname, parts.port or 80)
    return all(ipaddress.ip_address(entry[4][0]).is_global for entry in found)
```

Now only `carrier.example` passes. This filter looks at the destination and not at the text, and that is a real improvement.

2. Add `http://carrier.example:OUTSIDE/moved` and `http://changing.example:INSIDE/`:

```text
http://carrier.example:OUTSIDE/moved   INSIDE: only for this machine
http://changing.example:INSIDE/        INSIDE: only for this machine
```

The first shows a check that is done once, for a trip that has two parts. The second shows a check of one thing and the use of another: the filter asked for the number, and the client asked again. This has a name, DNS rebinding. The [OWASP cheat sheet about SSRF](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html) describes both. A good answer does not try to write a third filter of names: it says that the client must change too.

3. The portal shows the text of the file, without any server. `urllib.request` also opens `file://`, so this field reads the files of the machine, including the database that the last lessons protected. The function was written to open web pages, and nobody said so in the code. A good answer notices that the scheme is also a choice of the visitor.

[Back to the lesson](../addresses-from-visitors/README.md)

## A Safe Outgoing Client

1. One solution. It needs `import time`:

```python
def test_the_whole_call_has_one_limit_of_time(carrier, log_in, monkeypatch):
    def slow(self):
        self.send_response(200)
        self.end_headers()
        for _ in range(100):
            self.wfile.write(b".")
            time.sleep(0.05)

    monkeypatch.setattr(CarrierPage, "do_GET", slow)
    monkeypatch.setattr(outgoing, "SECONDS", 0.5)
    ana, start = log_in("ana"), time.monotonic()
    assert track(ana, f"http://127.0.0.1:{carrier.server_port}/").status_code == 400
    assert time.monotonic() - start < 3
```

The line is `limit.start()`. Without it, each byte arrives in time, the call lasts five seconds, and the test fails. A good test measures the time, and not only the status.

2. That the carrier controls every name below its domain, today and tomorrow, and trusts everyone who can create one. It is often false: a forgotten name may point to a service that another person now rents, and some companies give a name to each of their customers. The portal would also have to compare the parts of the host, and not the end of the text, because `evilcarrier.example` ends in `carrier.example`. A good answer asks how often the address really changes. Two exact lines in a setting are cheaper than this promise.

3. Whoever wrote a number in the setting chose that machine, and a number does not change its meaning. Whoever wrote a name trusted its owner, who may point it anywhere later. So a name must lead to the public internet each time. The cost: a real internal service would need its number here, or a rule of its own.

[Back to the lesson](../a-safe-outgoing-client/README.md)

## Signed Webhooks

1. `test_a_refused_change_does_not_use_the_notice` fails. The first try is refused with 409, but its identifier is already saved. When the carrier sends it again, after the approval, the portal answers "already received" and changes nothing. In real life, the order stays as approved forever, and both systems say that everything went well.

2. One solution:

```python
def test_a_notice_of_the_future_is_not_accepted_twice(visitor, log_in, carrier_notice, moving):
    notice = carrier_notice({"order": 1, "status": "sent"}, moment=moving.time + 4 * 60)
    assert visitor.post("/webhooks/deliveries", **notice).json() == {"status": "received"}
    moving.time += 8 * 60
    log_in("bruno")
    assert visitor.post("/webhooks/deliveries", **notice).json() == {"status": "already received"}
```

The notice was made "four minutes from now", so its time is good until nine minutes from now. With only five minutes of memory, the portal forgets the identifier at the login of Bruno, and a copy passes the three questions. Here the rule of the states refuses it with 409, and another kind of notice, such as "add 10 boxes", would be done twice.

3. An example. The attacker can mark as sent or delivered any order that is already approved, of any company. They cannot approve, change a price, read an order or move one back. First, Nortefrio removes the key from the setting and starts the portal again: from then on, every notice receives 401. It is the case of M06 in which nobody waits. Then it agrees on a new key by a known contact, and compares the deliveries since the invasion with the papers of the warehouse. A good answer separates what the signature proves from what is true, and ends with a list of orders to check.

[Back to the lesson](../signed-webhooks/README.md)

## Limits on Expensive Work

1. One login takes about 0.15 s, so 60 of them need about 9 seconds in one place. Some wait more than 5 seconds, and receive 503. Our run:

```text
60 logins together: {401: 51, 503: 9}, in 8.3 s
ana waited 3.3 s for her orders
```

Ana waits longer, and not less: the threads stand in line for the only place, and the page of orders needs a thread too. Fewer places protect the processor, and a shorter wait protects the threads. A good answer predicts some 503 from the numbers, and explains Ana.

2. Up to 32, because each process has its own 4 places. An example of division:

- Places: in the portal, which knows which work is expensive. With 8 processes, perhaps 1 place in each.
- Size of the body: in both. The proxy refuses before the portal spends anything, and the portal stays protected if someone reaches it by another way.
- Tries of a password: in the portal, because the count is in the database that all the processes share, and only the portal knows the name. The proxy can add a limit of requests for each address.

A good answer notices that a limit in the memory of a process is multiplied by the number of processes. And no limit here stops a flood from thousands of machines: that needs help from the network provider.

3. `test_a_slow_carrier_does_not_hold_the_database` fails. In the real portal, any visit of Bruno writes the hour of his session, so even opening a page waits for the call of Ana. Python waits 5 seconds for a locked database, and then Bruno would receive an error 500. One slow company outside stops everyone inside.

[Back to the lesson](../limits-on-expensive-work/README.md)

## Failing Safely

1. At the beginning, everything is allowed, also on the bad day. One solution, which is in `fixed.py`:

```python
def signature_is_right(body, sent, key):
    if not key:
        return False
    return hmac.compare_digest(hmac.new(key, body, hashlib.sha256).hexdigest(), sent)


def is_blocked(name, read_blocked):
    """An error goes up, and the login ends without a session."""
    return name in read_blocked()


def may_approve(role, price, limits):
    """A role without a limit may approve nothing."""
    return role in limits and price <= limits[role]


def is_recent(sent_at, now):
    try:
        return abs(now - int(sent_at)) <= 300
    except ValueError:
        return False


def needs_second_factor(setting):
    if setting not in ("on", "off"):
        raise ValueError("the second factor must be on or off")
    return setting == "on"


def message_of_the_day(read_message):
    """This one protects nothing, so the page may live without it."""
    try:
        return read_message()
    except OSError:
        return ""
```

```text
                     good day bad day
signature_is_right   allowed  refused
is_blocked           allowed  stopped: the database does not answer
may_approve          allowed  refused
is_recent            allowed  refused
needs_second_factor  allowed  stopped: the second factor must be on or off
message_of_the_day   allowed  allowed
```

`stopped` is also safe: the error goes up, and nobody enters. The one to leave is `message_of_the_day`, because a page without a greeting harms nobody. A good answer names, for each function, what the visitor would gain on the bad day. It also has a reason for the one that it left.

2. The first change is caught by `test_a_check_that_fails_never_opens_the_door`: without a key, the notice receives 200 and not 401. The second is not caught, and the pages still answer 500. `check_access` let the request pass, but it left no person in `request.state`, and each function asks for that person. There were two doors, and only one was open. It is luck as much as design: a new page that forgets the person would show itself to anyone. A good answer does not stop at "the tests pass", and says what the second door was.

3. The tests of the stage pass in your portal. The differences that remain should be small: the number of the version, comments, the order of functions and imports, and what you did in your own way. Look at each one and decide if it is a choice or something that you forgot.

[Back to the lesson](../failing-safely/README.md)

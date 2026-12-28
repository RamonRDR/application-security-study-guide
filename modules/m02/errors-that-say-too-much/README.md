# Errors That Say Too Much

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Give the visitor a short error and keep the details where the team can find them

## Prerequisites

[Slow Regular Expressions](../slow-regular-expressions/README.md) and the fixes of the earlier lessons in `my-stockgate`.

## Concepts

When the code breaks, two people need to know, and they need different things. The visitor needs to know that it did not work and what to do next. The team needs the exact line, the message and the time. The portal gives everything to the visitor: file names, code, the packages in use and sometimes a piece of data. For an attacker, that is a free map. It is also how many injections are found, because the page shows the query that broke.

The fix has two halves:

- **For the visitor:** a short sentence and a random reference.
- **For the team:** the details in the log, under the same reference. The visitor says the reference, and the team finds the line.

This is only for errors that nobody expected. An answer such as "The price was already approved" was written for the visitor, and it stays. For one format of error in an API, see [the error contract](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m04/error-contract/README.md), which is optional.

The log is a text with readers too, so the shape of this module comes back. If a value of the visitor has a line break, it can write a false line. With `%r`, Python shows the line break as `\n` and the entry stays in one line.

## Examples

You need an error that will always exist. A test can add a route that breaks to its own copy of the portal:

```python
def test_an_error_keeps_its_details_in_the_log(portal, visitor, caplog):
    @portal.get("/broken")
    def broken():
        raise RuntimeError("the password of the database is wrong")

    answer = visitor.get("/broken")
    assert answer.status_code == 500
    assert "password" not in answer.text and "Traceback" not in answer.text
    assert "the password of the database is wrong" in caplog.text
```

In `app/main.py`, change `import traceback` to `import logging` and `import secrets`. Below `LOCAL_NAMES`, add:

```python
log = logging.getLogger("stockgate")
```

And change what happens after `except Exception:`, including the comment of the flaw:

```python
            # The visitor receives a reference, and the log keeps the details under it.
            reference = secrets.token_hex(4)
            log.exception("error %s in %s %r", reference, request.method, request.url.path)
            return PlainTextResponse(f"Something went wrong. Reference: {reference}", 500)
```

## Expected results

Before the fix, the test fails because the page has the password message. After it, the test passes. This is a real error of the portal, a document whose name has 300 letters. The visitor receives:

```text
Something went wrong. Reference: 7e931330
```

And the terminal of the portal shows, shortened and on Linux:

```text
error 7e931330 in POST '/orders/1/documents'
Traceback (most recent call last):
  ...
  File "/tmp/m02/my-stockgate/app/orders.py", line 81, in add_document
OSError: [Errno 36] File name too long: '/tmp/m02/my-stockgate/data/documents/1/aaaa...
```

The last line has the folder of the server and the name chosen by the visitor. Both are useful to the team and neither should be in the page.

## Common errors

Showing only `str(error)`: that last line is exactly the message of the error. Hiding the error and not recording it: the attacker learns nothing, and neither do you. Answering 200 with "something went wrong": the programs that call you believe that it worked. Using a number that grows as the reference: it tells how many errors you had.

## Safety

The log is a copy of your data that more people read and that lasts longer. Never write in it passwords, session cookies, reset codes, keys or the whole body of a request. OWASP keeps [a list of what to leave out](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html). An exception can also carry a piece of data in its message, so the access to the log must be limited too.

## Guided activity

1. Read the attack `error-with-details` in `stockgate/attacks.py`. Which three ways of causing an error does it try? Which ones did the second lesson close?
2. A colleague says: "limit the name of the document and the flaw is closed". Explain why that is not the cause.
3. Predict the two outputs, then run in `python`:

```python
name = "ana\nERROR payment of order 3 refused"
print("ERROR wrong password for %s" % name)
print("ERROR wrong password for %r" % name)
```

4. Run all the tests and the checker with `M02`. Then compare your folder `app` with `stockgate/0.2/app`.

Compare with the [answer](../answers/README.md#errors-that-say-too-much).

## Summary

The visitor receives a short sentence and a reference. The team finds the details in the log, under the same reference. One place handles every unexpected error, and the log has no secret and no line written by a visitor.

## Navigation

[Guide](../../../README.md) · [Previous: Slow Regular Expressions](../slow-regular-expressions/README.md)

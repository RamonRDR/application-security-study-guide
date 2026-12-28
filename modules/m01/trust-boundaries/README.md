# Trust Boundaries

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Mark where data passes from someone you do not control to someone you do

## Prerequisites

[Drawing the Data Flow](../drawing-the-data-flow/README.md), with your flows numbered. If your numbers are different, use the drawing of its answer in this lesson.

## Concepts

The drawing shows where data travels. It does not show where the danger changes. A trust boundary is a line that you add where data passes between someone you do not control and something you do. On one side of the line, any value is possible. On the other, your code acts as if the value were good.

At each line, write three answers:

1. **Who is on the other side, and what proves it?** A cookie, a key, nothing.
2. **What comes in?** Everything that may arrive, and not only the form that you expect.
3. **What goes out, and who will see it?** Boundaries work in both directions.

Two kinds of boundary are easy to miss, because no cable or firewall marks them:

- **Inside the process.** Ana and Bruno use the same portal and the same table. The boundary between the two companies exists only if a line of code compares them.
- **In time.** The database is yours, but the comment inside it was chosen by a visitor yesterday. You control the box, not everything that is in it.

## Examples

Look at F6 closely. With the portal running, log in as `ana`, open order 1 and put this in "Address of the carrier":

```text
http://127.0.0.1:8000/health
```

Before you send it, predict: who will make the request to `/health`, the browser of Ana or the portal? Then look at the terminal of the portal.

## Expected results

The page shows the answer of `/health`:

```text
{"status":"ok","version":"0.1.0"}
```

The terminal has the two requests. The numbers after the address change each time:

```text
INFO:     127.0.0.1:36958 - "GET /health HTTP/1.1" 200 OK
INFO:     127.0.0.1:36946 - "POST /orders/1/tracking HTTP/1.1" 200 OK
```

The portal made the request to itself, while it was still answering Ana. On your machine the two are in the same place. On a real server they are not: Ana would be outside, and the portal would open for her an address that only the server reaches. The person chose the destination, and the request left from your side of the line.

This is the line of F6 in the table:

| Flow | Other side, and proof | Comes in | Goes out |
|---|---|---|---|
| F6 | Any machine that the person typed. No proof | Any text, up to 20,000 bytes, shown to the person | A request made from the position of the server |

## Common errors

Drawing one line around the whole company, "inside is safe": a curious employee and an invaded partner are inside. Trusting a partner because there is a contract: a contract does not check a message. Thinking that a hidden field or a check in the browser is on your side: everything in the browser is on the other side.

## Safety

Use only the address of your own portal in this example. Opening the address of another system from the portal is a request that you made, and it stays in the log of its owner with your address. Module M07 fixes this function.

## Guided activity

1. Add the section `## Trust boundaries`, with a table like the one above for F1 to F8. For the proof, find the function that checks it, or write "none".
2. The boundary between Serra Azul and Vale Verde is inside the portal. Which function has a line that keeps it, and which function should have one and does not?
3. There is a door that is not in your drawing, because FastAPI creates some pages by itself. With the portal running, run the command below in another terminal. It has no login. Who should see this page in a real portal?

```bash
python -c "import urllib.request as r; print(r.urlopen('http://127.0.0.1:8000/docs').status)"
```

Compare with the [answer](../answers/README.md#trust-boundaries).

## Summary

A boundary is where a value of someone else starts to be believed by your code. For each one, write who is there, what proves it, what comes in and what goes out. Look for the boundaries that no wire shows: between two companies in one table, and between yesterday and today.

## Navigation

[Guide](../../../README.md) · [Previous: Drawing the Data Flow](../drawing-the-data-flow/README.md) · [Next: Finding Threats with STRIDE](../finding-threats-with-stride/README.md)

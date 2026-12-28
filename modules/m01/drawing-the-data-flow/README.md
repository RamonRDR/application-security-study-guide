# Drawing the Data Flow

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Draw the people, processes, stores and connections of a system

## Prerequisites

[Who Would Attack](../who-would-attack/README.md) and the way of reading code of [Following a Request](../../m00/following-a-request/README.md).

## Concepts

In M00 you followed one request. Now you need all of them on one page, because the entry that nobody remembers is the entry that nobody protects. The drawing is called a data flow diagram, and it has only four kinds of things:

| Thing | What it is | In Stockgate |
|---|---|---|
| External | A person or a system that you do not control | The browser of a supplier |
| Process | Code of yours that runs | The portal |
| Store | Where data waits | The file `stockgate.db` |
| Flow | Data that goes from one to another | The comment that Ana sends |

Draw each flow as an arrow that starts at who begins the conversation, write on it what travels, and give it a number. The answer comes back by the same arrow. The numbers let you say "the threat at F2" for the rest of the module.

Do not draw functions or tables. A drawing with everything is a second copy of the code, and nobody keeps two copies equal. If it does not fit on one page, it has too much.

## Examples

Mermaid draws a diagram from text, and [GitHub shows it](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams) inside a Markdown file, in a code block with the name `mermaid`. The text stays readable in any editor. This is the path of a comment:

```mermaid
flowchart LR
    supplier([Browser of a supplier])
    portal[Portal]
    base[(stockgate.db)]
    supplier -->|F2 cookie and comment| portal
    portal <-->|F7 comments| base
```

To find the other entries, do not trust the menu. Ask the program. Create the file `list_routes.py` in `my-stockgate`:

```python
from app.main import create_app

for path, methods in create_app().openapi()["paths"].items():
    print(*(method.upper() for method in methods), path)
```

```bash
python list_routes.py
```

## Expected results

Each line has the methods and the address of one entry:

```text
GET /health
GET POST /login
POST /logout
GET POST /forgot
GET POST /reset
GET /mail
GET POST /profile
GET /staff/people
GET /orders
GET /orders/{order_id}
POST /orders/{order_id}/comments
POST /orders/{order_id}/price
POST /orders/{order_id}/documents
GET /orders/{order_id}/document
GET /feed/orders
POST /webhooks/deliveries
POST /orders/{order_id}/tracking
```

No page has a link to `/feed/orders` or to `/webhooks/deliveries`. A drawing made from the screens would forget both, and they are the two entries that systems use, not people.

The list has limits. It shows only the entries that FastAPI documents: the first page, `/`, is missing, because the code asked to leave it out. And no list of entries shows what goes **out** of the portal. For that, search the code for what opens a file, a database or an address.

## Common errors

Drawing from memory: draw from the program, and then ask a colleague what is missing. One arrow called "data": write which data. Joining the supplier and the staff in one box called "user": they can do different things, so they are two. Leaving out "only a small integration": it is an entry like the others.

## Safety

Write what kind of data travels, and never a value: "key", and not the key. Do not paste the drawing of a real system in a public site that draws diagrams, because the text may go to a server of someone else.

## Guided activity

1. Add the section `## Data flow` and draw the whole portal. Every address of the list must belong to one of your flows. Separate the person without a login, the supplier and the staff.
2. The portal has two stores. Find both, and say in which function each one is read.
3. One flow begins in the portal and goes to an external. Which one, and who chooses where it goes?

You may draw on paper, and use a table of flows in the file. Compare with the [answer](../answers/README.md#drawing-the-data-flow).

## Summary

Four kinds of things are enough: externals, processes, stores and numbered flows. Take the entries from the program and not from the screens, and look for what goes out in the code. One page, with names that everyone understands.

## Navigation

[Guide](../../../README.md) · [Previous: Who Would Attack](../who-would-attack/README.md) · [Next: Trust Boundaries](../trust-boundaries/README.md)

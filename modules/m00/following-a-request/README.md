# Following a Request

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Follow one request from the form to the database and mark each point that trusts its input

## Prerequisites

[Preparing the Environment](../preparing-the-environment/README.md), with the portal running.

## Concepts

To find a flaw in code, do not read every line. Follow one request, from the person to the database and back, and stop at each piece of data to ask three questions:

1. **Who chose this value?** The address, the fields of a form, the cookies, the headers and the name of a file all come from the visitor. A hidden field or a menu does not change that: any program can send a request without your page.
2. **What does the code believe about it?** For example: "this order belongs to this person".
3. **Where is that checked?** If you cannot point to the line, you found a point of blind trust.

Data does not become safe because it entered the database. It only waits there. A text saved today by Ana is still a text that Ana chose when the page shows it to the staff tomorrow.

## Examples

Follow the comment of an order. The page has a form that sends one field, `text`, to `/orders/2/comments`. This is the function that receives it, in `app/orders.py`:

```python
@router.post("/orders/{order_id}/comments")
def comment(db: Database, person: Person, order_id: int, text: Annotated[str, Form()]) -> Response:
    find_order(db, order_id, person)
    db.execute("INSERT INTO comments (order_id, author, text) VALUES (?, ?, ?)", (order_id, person["name"], text))
    return go_to(f"/orders/{order_id}")
```

And this is the line of `app/templates/order.html` that shows the comments:

```html
<ul>{% for comment in comments %}<li>{{ comment.author }}: {{ comment.text|safe }}</li>{% endfor %}</ul>
```

Now try it. Log in as `ana`, open order 2 and send this comment:

```text
Ready on <b>Monday</b>
```

Then change the number in the address of the browser from 2 to 3, and send a second comment there. In another terminal, in the same folder and with the environment active, look at what was saved:

```bash
python -m sqlite3 data/stockgate.db "SELECT * FROM comments"
```

## Expected results

The word "Monday" appears in bold, and order 3 is of Vale Verde, the competitor. With the second comment `Hello from ana`, the database has:

```text
(1, 2, 'ana', 'Ready on <b>Monday</b>')
(2, 3, 'ana', 'Hello from ana')
```

The path, with each point of trust:

| Data | Who chose it | What the code believes | Where it is checked |
|---|---|---|---|
| Session cookie | The visitor | It says who the person is | `current_person` looks for the session. But the numbers are 1, 2, 3... |
| `order_id`, in the address | The visitor | The order belongs to the person | Nowhere. `find_order` checks only that it exists |
| `text`, on its way to the database | The visitor | It is a value, not a piece of SQL | In the query: each `?` receives a value |
| `text`, on its way to the page | The visitor | It is good HTML | Nowhere. `safe` tells the template to trust it |

The same text is safe in one line of the table and dangerous in the next. So the question is never "is this text clean?", but "clean for what?".

## Common errors

Looking only at the forms: the address and the cookies are also input. Stopping at the database: half of the path is the way back. Reading `safe` as "this makes it safe": in Jinja2, it means "I promise that it is already safe", and nobody kept the promise.

## Safety

The bold word is enough to prove that the page trusts the text. A real attacker would send a script, and you do not need one to know that the door is open. Prove with the smallest thing that leaves no doubt.

## Guided activity

Follow the form of the page "Profile" in the same way, from `app/templates/profile.html` to `change_profile` and `profile`, in `app/people.py`.

1. Which fields does the page send? Which fields does the function accept?
2. Make a table like the one above, with the cookie, the phone, the greeting and any other field that you found.
3. The query is built with an f-string, `f"UPDATE people SET {column} = ? WHERE id = ?"`. Can the visitor choose the value of `column`? Point to the line that answers.

Do not fix anything yet. Compare with the [answer](../answers/README.md#following-a-request).

## Summary

Follow one request to the end and back. For each piece of data, say who chose it, what the code believes and where that is checked. A belief without a line that checks it is where you start to test.

## Navigation

[Guide](../../../README.md) · [Previous: Preparing the Environment](../preparing-the-environment/README.md) · [Next: Your First Security Test](../your-first-security-test/README.md)

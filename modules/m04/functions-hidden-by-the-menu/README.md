# Functions Hidden by the Menu

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Protect a function on the server, not only by hiding its link

## Prerequisites

[The Order of Someone Else](../the-order-of-someone-else/README.md).

## Concepts

In M00 you closed the page of the staff, which only the menu protected. That was one function. How do you know that there is no other? And what happens next month, when someone adds a button "only for the staff"?

Hiding a button is good for people: nobody wants to see what they cannot use. It is not a defense, because the page is only a suggestion. The visitor can send any request, with any method, whether a button exists or not. In the portal of today, `/docs` even prints the list of all the addresses for a visitor without a login.

So each function has two parts. The page decides what to show. The server decides what to allow, in the function itself. To review a system, look for every place where a page decides by role, and find the server check that goes with it.

Which answer? The two refusals of this module are different:

| Case | Answer | Why |
|---|---|---|
| A function that this role may not use | 403 | The function is the same for everyone, and is no secret |
| A record of another company | 404 | That the record exists is already information |

## Examples

Something is missing in the portal: nobody approves an order. Orders 1 and 3 came approved in the practice data. Nortefrio asks for a button that only the staff sees. A colleague writes it. In `app/templates/order.html`, put this in the place of the form that changes the price:

```html
{% if order.status == "open" and person.role == "supplier" %}
<form method="post" action="/orders/{{ order.id }}/price">
  <label>New price in cents <input name="price" type="number" min="1" required></label> <button>Change the price</button>
</form>
{% elif order.status == "open" %}
<form method="post" action="/orders/{{ order.id }}/approval"><button>Approve {{ order.price }} cents</button></form>
{% endif %}
```

And in `app/orders.py`, below `change_price`:

```python
@router.post("/orders/{order_id}/approval")
def approve(db: Database, person: Person, order_id: OrderId) -> Response:
    find_order(db, order_id, person)
    db.execute("UPDATE orders SET status = 'approved' WHERE id = ?", (order_id,))
    return go_to(f"/orders/{order_id}")
```

The page is right for Ana and for Carla. Now ask the server, in `tests/test_security.py`:

```python
def test_only_the_staff_approves(log_in):
    ana, carla = log_in("ana"), log_in("carla")
    assert "/orders/2/approval" not in ana.get("/orders/2").text
    assert "/orders/2/approval" in carla.get("/orders/2").text
    assert ana.post("/orders/2/approval").status_code == 403
    assert "3500 cents, open" in ana.get("/orders/2").text
    assert "3500 cents, approved" in carla.post("/orders/2/approval").text
```

After you see it fail, put the question in the first lines of `approve`:

```python
    if person["role"] != "staff":
        raise HTTPException(403, "Only the staff approves")
```

To find the other places where a page decides by role, search the templates. In PowerShell the command is the second one, which was not run for this lesson:

```bash
grep -rn "person.role" app/templates
```

```powershell
Select-String -Path app/templates/*.html -Pattern "person.role"
```

## Expected results

Without the check, the first two lines of the test pass, because the button is hidden, and Ana approves her own price:

```text
>       assert ana.post("/orders/2/approval").status_code == 403
E       AssertionError: assert 200 == 403
```

With it, the test passes. The search finds three lines:

```text
app/templates/profile.html:5:<p>{{ person.name }}, {{ person.company }}, {{ person.role }}</p>
app/templates/order.html:5:{% if order.status == "open" and person.role == "supplier" %}
app/templates/base.html:13:    {% if person.role == "staff" %}<a href="/staff/people">People</a>{% endif %}
```

The first only shows a text. The third is the page of M00, already protected. The second hides two functions, and you protected one of them.

## Common errors

Checking the role in the function that shows the form, and not in the one that receives it: they are two requests. Choosing an address that is hard to guess, such as `/staff-7f3a`: it is in the page of everyone who may use it, and in their history. Disabling the button with JavaScript: it runs in the browser of the visitor. Changing GET to POST: a form can send both.

## Safety

This version of `approve` does not look at the state of the order yet: a delivered order can go back to `approved`. You will repair it in [Abusing a Business Rule](../abusing-a-business-rule/README.md). When you leave a known hole, write where it is and when it closes.

## Guided activity

1. The page no longer shows the price form to Carla. Write the test that asks the server whether she can still change a price, see the result, and repair `change_price`. Why should the staff not have this power?
2. Choose 403 or 404 for each request, and give the reason: (a) Ana approves her own order 2; (b) Ana approves order 4, of Bruno; (c) Carla opens order 999; (d) Bruno opens `/staff/people`; (e) Ana reads a document of order 3.
3. The search in the templates cannot find every function. Which addresses of the portal have no button in any page? How would you find them?

Compare with the [answer](../answers/README.md#functions-hidden-by-the-menu).

## Summary

A page shows, and the server allows. For every link or button that depends on the role, look for the check in the function that receives the request, and write the test that sends it without the button. Use 403 for a function and 404 for a record of someone else.

## Navigation

[Guide](../../../README.md) · [Previous: The Order of Someone Else](../the-order-of-someone-else/README.md) · [Next: Fields Nobody Should Send](../fields-nobody-should-send/README.md)

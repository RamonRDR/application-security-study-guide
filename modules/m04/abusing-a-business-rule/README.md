# Abusing a Business Rule

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Find a valid request that breaks the business and protect each change of state

## Prerequisites

[One Place to Decide](../one-place-to-decide/README.md).

## Concepts

Carla opens order 2 and sees 3500 cents. While she reads, Ana changes the price to 9900. Carla presses "Approve". The portal approves 9900. Everyone was logged in, each one used a function of their own role, the order was the right one and every field was valid. No check of this module sees a problem, and Nortefrio pays almost three times what it accepted.

This is the abuse of a business rule. A tool does not find it, because it does not know what the business promised. You find it by asking, for each action:

- **In which state?** Can it happen too early, too late, or backwards?
- **What did the person see?** Is it still true when the request arrives?
- **How many times?** What if the same request comes twice, or a thousand times?
- **How much?** What do zero, a negative number or a huge one mean here?

For the first question, write the states of an order and the only ways between them:

| New state | From | Who |
|---|---|---|
| `approved` | `open` | The staff, with the price that it saw |
| `sent` | `approved` | The carrier |
| `delivered` | `approved` or `sent` | The carrier |

Nothing goes back, and what is not in the table is refused. The last detail is the time. "Read the state, then change it" are two steps, and something may happen between them. One command can do both: `UPDATE ... WHERE status = 'open'` changes the row only if the state is still that one, and `rowcount` tells if it changed any.

## Examples

The two stories as tests, in `tests/test_security.py`:

```python
def test_the_staff_approves_the_price_that_it_saw(log_in):
    ana, carla = log_in("ana"), log_in("carla")
    assert "Approve 3500 cents" in carla.get("/orders/2").text
    ana.post("/orders/2/price", data={"price": "9900"})
    assert carla.post("/orders/2/approval", data={"price": "3500"}).status_code == 409
    assert "9900 cents, open" in ana.get("/orders/2").text
    assert "9900 cents, approved" in carla.post("/orders/2/approval", data={"price": "9900"}).text


def test_a_delivery_never_goes_back(visitor, log_in):
    def notice(order, status):
        return visitor.post("/webhooks/deliveries", json={"order": order, "status": status}).status_code

    assert [notice(2, "sent"), notice(2, "delivered"), notice(999, "sent")] == [409] * 3
    assert [notice(1, "sent"), notice(1, "delivered"), notice(1, "sent")] == [200, 200, 409]
    assert log_in("carla").post("/orders/1/approval", data={"price": "12000"}).status_code == 409
    assert "12000 cents, delivered" in log_in("ana").get("/orders/1").text
```

The form of the approval now carries the price that Carla sees. In `app/templates/order.html`:

```html
<form method="post" action="/orders/{{ order.id }}/approval">
  <input type="hidden" name="price" value="{{ order.price }}"> <button>Approve {{ order.price }} cents</button>
</form>
```

In `app/orders.py`:

```python
@router.post("/orders/{order_id}/approval")
def approve(mine: MyOrders, order_id: OrderId, price: Annotated[int, Form(ge=1, le=10**9)]) -> Response:
    mine.approve(order_id, price)
    return go_to(f"/orders/{order_id}")
```

In `app/store.py`, import `Any`, add the table of the states below `SORTS`, and replace the methods `change_price` and `approve`:

```python
from typing import Annotated, Any

# From which states an order may arrive at each one. A new order is open, and nothing goes back.
BEFORE = {"approved": ("open",), "sent": ("approved",), "delivered": ("approved", "sent")}


    def change_price(self, order_id: int, price: int) -> None:
        self.find(order_id)
        self._change("price = :price", "status = 'open'", {"id": order_id, "price": price},
                     "The price was already approved")

    def approve(self, order_id: int, price: int) -> None:
        """The price is the one that the person saw. If it changed in the meantime, nobody approved the new one."""
        self.find(order_id)
        self._change("status = 'approved'", "status = 'open' AND price = :price", {"id": order_id, "price": price},
                     "The order changed. Look at it again before you approve it")

    def _change(self, new: str, condition: str, values: dict[str, Any], refusal: str) -> None:
        """Check and change in one command, so that nothing happens between the two."""
        changed = self.db.execute(f"UPDATE orders SET {new} WHERE {self.rule} AND id = :id AND {condition}",
                                  {"company": self.company, **values})
        if changed.rowcount == 0:
            raise HTTPException(409, refusal)
```

And the function of the carrier, at the end of the same file:

```python
def record_delivery(db: sqlite3.Connection, order_id: int, status: str) -> None:
    """For the carrier. An order that nobody approved cannot be on its way."""
    before = BEFORE[status]
    marks = ", ".join("?" * len(before))
    changed = db.execute(f"UPDATE orders SET status = ? WHERE id = ? AND status IN ({marks})",
                         (status, order_id, *before))
    if changed.rowcount == 0:
        raise HTTPException(409, "This order cannot have this status now")
```

One older test must change with the rule. In `test_only_the_staff_approves`, the last line sends the price:

```python
    assert "3500 cents, approved" in carla.post("/orders/2/approval", data={"price": "3500"}).text
```

## Expected results

Before the fix, both tests fail. The second one shows that the carrier may deliver an order that nobody approved, and even one that does not exist:

```text
E       AssertionError: assert 200 == 409
E       assert [200, 200, 200] == [409, 409, 409]
```

After it, all the tests pass. This is also the moment to check the whole module:

```bash
python ../application-security-study-guide/practice/check.py M04
```

```text
4 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

The checker does not know the story of Carla. It accepted your portal before this lesson too.

## Common errors

Believing the hidden price: the portal never saves it. It only compares it with the price of the table, so a changed value ends in a refusal. Forgetting `rowcount`: the command changes nothing, and the page says that everything went well. Listing the forbidden steps, "not from `delivered` to `sent`": the list is never complete. Checking only in the page, by hiding the button of an approved order: you know this one already.

## Safety

In a real store, "testing" a discount twice or ordering a negative quantity is fraud, even if the page accepts it. Report it with the smallest example, in an environment of tests and with permission.

## Guided activity

1. This test puts an approval exactly between the two steps. Predict its result with `change_price` of [Separating Companies](../separating-companies/README.md) and with the new one. Then run it with both.

```python
from fastapi import HTTPException

from app.store import Orders


def test_an_approval_between_the_look_and_the_change(portal, monkeypatch):
    first, second = connect(portal.state.folder), connect(portal.state.folder)
    ana = first.execute("SELECT * FROM people WHERE name = 'ana'").fetchone()
    find = Orders.find

    def slow_find(orders, order_id):
        order = find(orders, order_id)
        second.execute("UPDATE orders SET status = 'approved' WHERE id = 2")
        second.commit()
        return order

    monkeypatch.setattr(Orders, "find", slow_find)
    with pytest.raises(HTTPException):
        Orders(first, ana).change_price(2, 99000)
    first.close()
    second.close()
```

2. For each new function of Nortefrio, write one valid request that breaks the business, the rule that was missing, and where to check it: (a) a coupon of 10% for the first order of a supplier, typed in the form of an order; (b) a form that returns boxes, with the fields `order` and `quantity`; (c) free reservations of the unloading dock, one hour each.
3. A supplier wants to cancel an order until it leaves. Add the state `canceled` to the table of this lesson. Which line changes in `BEFORE`? Does a price change, an approval or a delivery of a canceled order need new code?

Compare with the [answer](../answers/README.md#abusing-a-business-rule).

## Summary

A valid request can still break a promise. Write the states and the ways between them, send with an approval what the person saw, and check and change in one command. For each function ask: in which state, seen by whom, how many times and how much.

## Navigation

[Guide](../../../README.md) · [Previous: One Place to Decide](../one-place-to-decide/README.md) · [Next: Testing Every Role](../testing-every-role/README.md)

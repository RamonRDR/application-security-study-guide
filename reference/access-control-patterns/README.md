# Access Control Patterns

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

How a service decides who may use each function, record and field, and refuses when no rule says yes.

## Object-Level Authorization

Compares each record with the person who asks. Without it, changing a number in the address opens the data of someone else, a flaw known as IDOR or BOLA.

**Form**

```sql
SELECT columns FROM table WHERE id = :id AND owner = :person_of_the_session
```

**Example**

```python
order: sqlite3.Row | None = self.db.execute(
    f"SELECT * FROM orders WHERE {self.rule} AND id = :id", {"company": self.company, "id": order_id}).fetchone()  # nosec B608
if order is None:
    raise HTTPException(404, "No such order")
```

**Caution:** Check every door of the record: the page, the comments, the documents and each change. A 404 for both "not yours" and "does not exist" does not confirm the number.

**Learn:** [The Order of Someone Else](../../modules/m04/the-order-of-someone-else/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html)

## Function-Level Authorization

Checks the role on the server before a function runs, and not only when the menu is drawn.

**Form**

```python
if person["role"] not in roles_of_this_function:
    raise HTTPException(403, "You may not do this")
```

**Example**

```python
RULES = {
    "POST /orders/{order_id}/price": SUPPLIER,
    "POST /orders/{order_id}/approval": STAFF,
}
```

**Caution:** A hidden button is not a permission. Test the address directly, with a login of the wrong role.

**Learn:** [Functions Hidden by the Menu](../../modules/m04/functions-hidden-by-the-menu/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)

## Default Deny Policy

Keeps the rules in one table, reads it before every function and refuses an address that is not there. A forgotten rule becomes a closed door.

**Form**

```python
app = FastAPI(dependencies=[Depends(check_every_request)])
```

**Example**

```python
if rule is None or person["role"] not in rule:
    raise HTTPException(403, "You may not do this")
```

**Caution:** Do not add "allow when there is no rule" to make a test pass. The table answers who may use the address, and not which records this person reaches.

**Learn:** [One Place to Decide](../../modules/m04/one-place-to-decide/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)

## Form Field Allowlist

Names the fields that a form may change, so that an extra field such as `role` has no effect. The flaw is known as mass assignment.

**Form**

```sql
UPDATE table SET allowed_1 = :a, allowed_2 = :b WHERE id = :person_of_the_session
```

**Example**

```python
db.execute("UPDATE people SET phone = ?, greeting = ? WHERE id = ?", (phone, greeting, person["id"]))
```

**Caution:** A list of forbidden fields forgets the next column. Never copy a whole form into a record.

**Learn:** [Fields Nobody Should Send](../../modules/m04/fields-nobody-should-send/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Mass_Assignment_Cheat_Sheet.html)

## Response Field Allowlist

Names the columns that an answer may show, so that a new column does not leave the system by itself.

**Form**

```sql
SELECT shown_1, shown_2 FROM table
```

**Example**

```python
def every_order(db: sqlite3.Connection) -> list[sqlite3.Row]:
    """For the accounting system, which has no company. The columns are listed, so a new one does not leave."""
    return db.execute("SELECT id, company, item, price, status FROM orders ORDER BY id").fetchall()
```

**Caution:** Hiding a field in the page is not enough: whoever reads the answer sees it. Look at the JSON, and not only at the screen.

**Learn:** [Fields Nobody Should Send](../../modules/m04/fields-nobody-should-send/README.md) · [Documentation](https://api-security.owasp.org/editions/2023/en/0xa3-broken-object-property-level-authorization/)

## Tenant Filter

Puts the company in every query of a shared table, in one class that already knows who asks. Forgetting it becomes hard.

**Form**

```sql
SELECT columns FROM shared_table WHERE company = :company_of_the_session AND other_conditions
```

**Example**

```python
self.rule = "1 = 1" if person["role"] == "staff" else "company = :company"
self.company = person["company"]
```

**Caution:** The company comes from the session, and never from the form or the address. Give a name to each exception, such as the feed of the accounting system.

**Learn:** [Separating Companies](../../modules/m04/separating-companies/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Multi_Tenant_Security_Cheat_Sheet.html)

## State Transition Check

Checks the state and changes it in one command, so that a valid request at the wrong moment changes nothing.

**Form**

```sql
UPDATE table SET status = 'next' WHERE id = :id AND status = 'expected'
```

**Example**

```python
self._change("status = 'approved'", "status = 'open' AND price = :price", {"id": order_id, "price": price},
             "The order changed. Look at it again before you approve it")
```

**Caution:** Reading the state first and changing it later leaves a space between the two. Look at `rowcount`: zero means that nothing changed, and the answer must say so.

**Learn:** [Abusing a Business Rule](../../modules/m04/abusing-a-business-rule/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Business_Logic_Security_Cheat_Sheet.html)

## Role and Route Test Table

Lists by hand what each role receives at each address, makes a test of each cell and fails when a new route is not in the table.

**Form**

```python
TABLE = [("METHOD", "/path", {"role": {200}, "other role": {403}, "nobody": {401}})]
```

**Example**

```python
def test_no_address_is_missing_from_the_table(portal: FastAPI) -> None:
    found = {(method, route.path) for route in iter_route_contexts(portal.routes) for method in route.methods or ()}
    assert found == {(method, path) for method, path, _ in TABLE}
```

**Caution:** Do not build the table from the policy: a copy repeats its mistakes. The companies, the fields and the states need tests of their own.

**Learn:** [Testing Every Role](../../modules/m04/testing-every-role/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Testing_Automation_Cheat_Sheet.html)

---

[Guide](../../README.md) · [Reference](../README.md) · [Previous: Sessions and Tokens](../sessions-and-tokens/README.md) · [Next: Browser Attacks](../browser-attacks/README.md)

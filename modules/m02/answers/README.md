# M02: Answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Data That Becomes Code

1. All three are injections:

| Place | From the code | From the visitor | Interpreter |
|---|---|---|---|
| The query in `orders` | Everything else | `search`, between the quotes | SQLite |
| The greeting in `profile` | Nothing | The whole text, saved before | Jinja2 |
| The comment in `order.html` | The page around it | `comment.text`, saved before | The browser |

This module fixes the first two. The third depends on how browsers work, and M05 fixes it. The greeting is the extreme case: the visitor writes the whole template.

2. No. `rule` has one of two texts, and both are written in the function. The role of the person only chooses between them.
3. An item with `;`, such as `Boxes; large`, creates one more column, and a line break creates one more row. Use the module `csv` of Python, which puts quotes around such values. A good answer names the character, the interpreter (the program that reads the columns) and a format that marks the limits.

[Back to the lesson](../data-that-becomes-code/README.md)

## Validating at the Border

1. In `app/partners.py`:

```python
from pydantic import BaseModel, Field

from app.orders import OrderId, find_order
```

```python
class Delivery(BaseModel):
    order: int = Field(ge=1, le=2**63 - 1)
    status: Literal["sent", "delivered"]
```

In `tracking`, change `order_id: int` to `order_id: OrderId`. The test:

```python
def test_the_notice_of_the_carrier_has_a_possible_number(visitor):
    assert visitor.post("/webhooks/deliveries", json={"order": 10**30, "status": "sent"}).status_code == 422
```

2. The guide uses 200 for the greeting, which is one sentence, and 1000 for a comment, which is a paragraph. Other numbers are fine if the reason comes from the use. In `app/people.py`, below `PHONE` and after the check of the phone:

```python
LONGEST_GREETING = 200
```

```python
    if len(str(form.get("greeting", ""))) > LONGEST_GREETING:
        raise HTTPException(422, "The greeting is too long")
```

In `app/orders.py`, the function `comment` receives `text: Annotated[str, Form(max_length=1000)]`. The test:

```python
def test_long_texts_are_refused(log_in):
    ana = log_in("ana")
    assert ana.post("/profile", data={"greeting": "a" * 201}).status_code == 422
    assert ana.post("/orders/1/comments", data={"text": "a" * 1001}).status_code == 422
```

3. All three. The 43 tests pass, the two that wait for M04 are still `xfailed`, and the checker says:

```text
problem: sql-in-the-search: the attack still works
problem: greeting-runs-as-a-template: the attack still works
problem: error-with-details: the attack still works
3 flaw(s) attacked, 13 normal use(s): 3 problem(s).
```

The text `' OR 1 = 1 --` has 13 characters and is a valid search. For the errors, you closed two entrances of three. The last lesson finds the third and explains why closing entrances one by one is not enough.

[Back to the lesson](../validating-at-the-border/README.md)

## SQL Injection in the Portal

1. It is safe, and it does not sort. SQLite receives the value `'price'`, a text that is equal for every row, so the choice has no effect. No error appears, and a test is what shows it.
2. For Ana, the tape (`Packing tape`) costs less than the boxes (`Paper boxes`):

```python
def test_the_order_of_the_list_is_one_of_three(log_in):
    ana = log_in("ana")
    page = ana.get("/orders", params={"sort": "price"}).text
    assert page.index("Packing tape") < page.index("Paper boxes")
    assert ana.get("/orders", params={"sort": "price DESC"}).status_code == 422


def test_the_wildcards_are_common_characters(log_in):
    ana = log_in("ana")
    for search in ("%", "_", "\\"):
        assert "Paper boxes" not in ana.get("/orders", params={"search": search}).text
```

3. Import `Literal` together with `Annotated`. Below `OrderId`:

```python
# The name of a column cannot be a parameter, so the visitor chooses a key and the code has the SQL.
SORTS = {"number": "id", "item": "item, id", "price": "price, id"}
```

The function, complete:

```python
@router.get("/orders", response_class=HTMLResponse)
def orders(request: Request, db: Database, person: Person,
           search: Annotated[str, Query(max_length=100)] = "",
           sort: Literal["number", "item", "price"] = "number") -> Response:
    rule = "1 = 1" if person["role"] == "staff" else "company = :company"
    query = f"SELECT * FROM orders WHERE {rule} AND item LIKE :search ESCAPE '\\' ORDER BY {SORTS[sort]}"
    found = db.execute(query, {"company": person["company"], "search": f"%{as_text(search)}%"}).fetchall()
    return pages.TemplateResponse(request, "orders.html", {
        "person": person, "orders": found, "search": search, "sort": sort, "sorts": SORTS})
```

`Literal` answers 422 to any other text, and `SORTS` guarantees that only SQL of your code enters the query. In `app/templates/orders.html`, change the form:

```html
<form>
  <label>Item <input name="search" value="{{ search }}" maxlength="100"></label>
  <label>Order by <select name="sort">{% for name in sorts %}<option{% if name == sort %} selected{% endif %}>{{ name }}</option>{% endfor %}</select></label>
  <button>Search</button>
</form>
```

The 46 tests pass, and the checker accepts `sql-in-the-search`.

[Back to the lesson](../sql-injection-in-the-portal/README.md)

## Running System Commands

1. The visitor chooses `name`, when the document is sent. `folder` has only the number of the order, but the function does not know that. The name `note.txt && echo this also ran` proves the shell. The name `--version` proves the option: `tar` prints its version and packs nothing.
2. `cwd` takes the place of `cd`, and `check=True` turns a failure into an exception:

```python
def pack(folder, name):
    subprocess.run(["tar", "-czf", "copy.tar.gz", "--", name], cwd=folder, check=True, timeout=30)
```

3. The standard library already does it:

```python
def pack(folder, name):
    with tarfile.open(folder / "copy.tar.gz", "w:gz") as copy:
        copy.add(folder / name, arcname=name)
```

This is the best one here: nothing reads a command line. No version checks if `name` leaves the folder, with `..` for example. That is another flaw, and M07 is about it.

[Back to the lesson](../running-system-commands/README.md)

## Templates from Users

1. The script shows:

```text
greeting: Hello, {{ company }}!
  in turns: Hello, 555-0101 Ltd!
  once:     Hello, {{ phone }} Ltd!
greeting: {{ 111 * 111 }} and {{ role }}
  in turns: {{ 111 * 111 }} and {{ role }}
  once:     {{ 111 * 111 }} and {{ role }}
```

2. A value became a command. In the second turn, the name of the company is read again, and its `{{ phone }}` is obeyed. Here the damage is small, but with a secret among the values it would not be. `fill_once` reads the text of the greeting one time and never reads the values. In both, a name outside the list stays as text.
3. Advantage: it is ready, reads the text once and only replaces names, without attributes or calculations. Limit: `$` is common in texts with prices. `substitute` raises `ValueError` with `$5`, and `safe_substitute` leaves it as it is. People also have to learn that `$$` means one `$`. Another good limit: the people already know `{{ company }}`, and their saved greetings would stop working.

[Back to the lesson](../templates-from-users/README.md)

## Unsafe Deserialization

1. Only the third is accepted:

- With `role`: refused by the line of the fields. A field that nobody expects is refused, not ignored in silence.
- With `7`: refused by the line of `search`, because it is not a text.
- With `' OR 1 = 1 --`: accepted, and that is right. It is a valid text. The parameter of the query is what makes it harmless.
- The list: refused by the line of the fields, because it is not a `dict`.

2. Write a text in the ISO format, with `date.today().isoformat()`, and read it with `date.fromisoformat(...)`, which raises `ValueError` for a text that is not a date. Check first that the value is a text, and add `"date"` to the expected fields. Decide also if a date in the future makes sense.
3. For example: first, the service starts to write only JSON. Second, a script that runs once, on that disk, reads each old file with pickle, writes it as JSON and passes it through the same validation. Third, delete the old files and the code that reads pickle.

A good plan ends with no `pickle.loads` in the service, keeps a copy until the conversion is checked, and says why the old files can be trusted: only the service wrote them.

[Back to the lesson](../unsafe-deserialization/README.md)

## Slow Regular Expressions

1. A: yes, in very many ways, because a repetition is inside another. B: no, one repetition reads everything. C: yes, but in fewer ways: only the point between the two parts moves.
2. Only A is slow with these sizes, and the script stops early. B and C stay in thousandths of a millisecond.
3. C was slow too, and short inputs hid it. On the same machine:

```text
slow [0-9]+[0-9]+
  1000 digits:      2.555 ms
  2000 digits:     10.045 ms
  4000 digits:     40.110 ms
  8000 digits:    162.599 ms
```

Twice the size costs about four times more. It is a slower growth than A, where two characters do that. With a limit of 100 characters, C does no harm. Without a limit, a long text does.

4. A is `[0-9]*`: digits, or nothing. C is `[0-9]{2,}`: two digits or more. To be sure that a new expression accepts the same texts, compare both with many short texts. The test of this lesson, in `tests/test_practice_m02.py`, does that with every text of up to six characters.

[Back to the lesson](../slow-regular-expressions/README.md)

## Errors That Say Too Much

1. A huge number in the address of an order, a huge number in the notice of the carrier, and a document with a name of 300 letters and `.txt`. The limits of `OrderId` and `Delivery` closed the first two.
2. The cause is the handler that shows the details, not the name. With the name limited, a full disk or a locked database would show the same page. Limiting the name is good, and it is another job: M07 comes back to the files. A good answer gives one error that no validation can prevent.
3. The first one looks like two errors, and the second of them never happened:

```text
ERROR wrong password for ana
ERROR payment of order 3 refused
ERROR wrong password for 'ana\nERROR payment of order 3 refused'
```

In the portal, the framework already removes the line breaks from `request.url.path`. The `%r` does not depend on that, and it is a good habit for any value that a visitor chose.

4. The 48 tests pass, if you wrote the ones of the guide, and the checker accepts the module:

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py M02
```

```text
3 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

To compare in Bash:

```bash
diff -r -x __pycache__ app ../application-security-study-guide/stockgate/0.2/app
```

In PowerShell, compare one file at a time. This command was not run for this lesson:

```powershell
Compare-Object (Get-Content app/main.py) (Get-Content ../application-security-study-guide/stockgate/0.2/app/main.py)
```

You will find small differences: the version, some annotations of types, the order of a few lines and the `maxlength` of the profile page. In two places your copy is ahead: the page of the staff and the price after the approval, which you fixed in M00 and the stages fix only in 0.4. The stage is one good solution, not the only one.

[Back to the lesson](../errors-that-say-too-much/README.md)

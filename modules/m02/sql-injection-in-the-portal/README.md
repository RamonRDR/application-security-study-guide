# SQL Injection in the Portal

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Prove and close the injection in the search, including the parts that cannot be parameters

## Prerequisites

[Validating at the Border](../validating-at-the-border/README.md). For a review of parameters, see [parameterized queries](https://github.com/RamonRDR/sql-study-guide/blob/v1.0.1/modules/m10/parameterized-queries/README.md), which is optional.

## Concepts

The search of the portal puts the text of the visitor between two quotes:

```sql
SELECT * FROM orders WHERE company = :company AND item LIKE '%tape%' ORDER BY id
```

The first condition is the rule that separates the companies. If the visitor closes the quote, the rest of the text is SQL, and the rule can be cancelled. So this flaw is not about the search: it gives access to everything that the query can reach.

A query has three kinds of parts, and each one needs its own defense:

| Part | Example | Defense |
|---|---|---|
| A value | The item | A parameter |
| A pattern | `%` and `_` in `LIKE` | A parameter, with the wildcards escaped |
| A piece of SQL | The column of `ORDER BY` | A fixed list in the code, and the visitor only chooses |

## Examples

Start the portal, log in as `ana` at `http://127.0.0.1:8000` and search for this text:

```text
' OR 1 = 1 --
```

The quote closes the value, `OR 1 = 1` is true for every row, and `--` turns the rest of the line into a comment. Write the proof as a test, in `tests/test_security.py`:

```python
def test_the_search_is_only_text(log_in):
    ana = log_in("ana")
    for search in ("' OR 1 = 1 --", "'"):
        answer = ana.get("/orders", params={"search": search})
        assert answer.status_code == 200
        assert "Vale Verde" not in answer.text
```

Now fix the cause, in `orders`, and delete the comment of the flaw. The f-string keeps only `rule`, which the code wrote:

```python
    query = f"SELECT * FROM orders WHERE {rule} AND item LIKE :search ORDER BY id"
    found = db.execute(query, {"company": person["company"], "search": f"%{search}%"}).fetchall()
```

```bash
python -m pytest -q tests/test_security.py
python ../application-security-study-guide/practice/check.py sql-in-the-search
```

## Expected results

Before the fix, Ana sees the four orders, with the prices of Bruno. The test fails for that reason. The output is shortened:

```text
E             'Vale Verde' is contained here:
E               ></td><td>Vale Verde</td><td>Wooden pallets</td><td>48000</td><td>approved</td></tr>
```

After it, the same search finds nothing, because no item has that text, and the checker reports `0 problem(s)`. The single quote also stops causing an error.

One thing is left. Search for `%`: Ana sees all of her orders, although no item has a percent sign. It is not a leak, because the rule of the company still holds. But the search promises to look for a text. In SQLite, [`ESCAPE` chooses a character](https://www.sqlite.org/lang_expr.html) that turns the wildcards into common ones. Above `find_order`, add:

```python
def as_text(search: str) -> str:
    """In LIKE, % and _ are wildcards. The backslash turns them into common characters."""
    return re.sub(r"([\\%_])", r"\\\1", search)
```

And use it in the query:

```python
    query = f"SELECT * FROM orders WHERE {rule} AND item LIKE :search ESCAPE '\\' ORDER BY id"
    found = db.execute(query, {"company": person["company"], "search": f"%{as_text(search)}%"}).fetchall()
```

## Common errors

Removing words such as `OR` and `UNION`: the checker tries `' or/**/2>1 --`, in small letters and without spaces, and it works. An item called `ORANGE LABELS` also stops being found. Doubling the quotes by hand: it is easy to forget in one query, and the parameter never forgets. Believing that a parameter works anywhere: it takes the place of a value, never of a column or a table.

## Safety

The condition `1 = 1` only shows more rows. Never prove an injection with a command that changes or deletes data. In a system of another person, not even the quote is allowed without permission.

## Guided activity

The staff wants to sort the list by `number`, `item` or `price`, with the address `/orders?sort=price`.

1. A colleague suggests `ORDER BY :sort`, "because parameters are safe". Predict what the list shows, and why.
2. Write a test for a good choice and for `price DESC`, which must receive 422.
3. Implement it with a dictionary from the choice to the SQL. Add a test for the wildcards too.

Compare with the [answer](../answers/README.md#sql-injection-in-the-portal).

## Summary

Values go in parameters. Wildcards of `LIKE` are escaped. Columns and directions come from a fixed list in the code. A filter of words recognizes one attack; the separation closes the cause.

## Navigation

[Guide](../../../README.md) · [Previous: Validating at the Border](../validating-at-the-border/README.md) · [Next: Running System Commands](../running-system-commands/README.md)

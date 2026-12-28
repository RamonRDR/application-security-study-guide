# Search without Injection: solution

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Files

[`app/count.py`](../../../practice/m09/search-without-injection/answer/app/count.py)

```diff
@@ -1,6 +1,7 @@
-"""How many plants a search finds, for the button of the page. This file has defects on purpose."""
+"""How many plants a search finds, for the button of the page."""
 from fastapi import APIRouter
 
 from app.database import Database
+from app.search import CONDITIONS, values
 
 router = APIRouter()
@@ -9,8 +10,4 @@
 @router.get("/plants/count")
 def count(db: Database, term: str = "", category: str = "") -> dict[str, int]:
-    # An apostrophe broke the page once, so somebody doubled it here.
-    term = term.replace("'", "''")
-    query = f"SELECT COUNT(*) FROM plants WHERE published = 1 AND name LIKE '%{term}%'"
-    if category:
-        query += f" AND category = '{category}'"
-    return {"count": db.execute(query).fetchone()[0]}
+    query = f"SELECT COUNT(*) FROM plants WHERE {CONDITIONS}"
+    return {"count": db.execute(query, values(term, category)).fetchone()[0]}
```

[`app/plants.py`](../../../practice/m09/search-without-injection/answer/app/plants.py)

```diff
@@ -1,6 +1,9 @@
-"""The list of plants. This file has defects on purpose."""
+"""The list of plants."""
+from typing import Literal
+
 from fastapi import APIRouter
 
 from app.database import Database
+from app.search import COLUMNS, CONDITIONS, DIRECTIONS, values
 
 router = APIRouter()
@@ -8,11 +11,6 @@
 
 @router.get("/plants")
-def plants(db: Database, term: str = "", category: str = "", sort: str = "name",
-           direction: str = "asc") -> list[dict[str, str | int]]:
-    query = f"SELECT id, name, category, price FROM plants WHERE published = 1 AND name LIKE '%{term}%'"
-    if category:
-        query += f" AND category = '{category}'"
-    if sort == "newest":
-        sort = "id"
-    query += f" ORDER BY {sort} {direction}, id"
-    return [dict(row) for row in db.execute(query)]
+def plants(db: Database, term: str = "", category: str = "", sort: Literal["name", "price", "newest"] = "name",
+           direction: Literal["asc", "desc"] = "asc") -> list[dict[str, str | int]]:
+    query = f"SELECT id, name, category, price FROM plants WHERE {CONDITIONS} ORDER BY {COLUMNS[sort]} {DIRECTIONS[direction]}, id"
+    return [dict(row) for row in db.execute(query, values(term, category))]
```

[`app/search.py`](../../../practice/m09/search-without-injection/answer/app/search.py)

```python
"""The conditions of a search, for every route that needs them. The visitor never writes a piece of SQL."""
import re

CONDITIONS = "published = 1 AND name LIKE :pattern ESCAPE '\\' AND (:category = '' OR category = :category)"
# The name of a column cannot be a parameter. The visitor chooses a key, and the SQL is always from here.
COLUMNS = {"name": "name", "price": "price", "newest": "id"}
DIRECTIONS = {"asc": "ASC", "desc": "DESC"}


def values(term: str, category: str) -> dict[str, str]:
    """In LIKE, % and _ are wildcards. The backslash turns them, and itself, into common characters."""
    return {"pattern": "%" + re.sub(r"([\\%_])", r"\\\1", term) + "%", "category": category}
```

[`tests/test_injection.py`](../../../practice/m09/search-without-injection/answer/tests/test_injection.py)

```python
"""Each test sends a text that would change the query, to each place that receives one."""
import pytest

ROUTES = ["/plants", "/plants/count"]
QUOTE = "' OR 1 = 1 --"


def found(client, route, **choices):
    answer = client.get(route, params=choices)
    assert answer.status_code == 200
    return answer.json()["count"] if route.endswith("count") else len(answer.json())


@pytest.mark.parametrize("route", ROUTES)
@pytest.mark.parametrize("field", ["term", "category"])
def test_a_quote_does_not_end_the_text(client, route, field):
    assert found(client, route, **{field: QUOTE}) == 0


@pytest.mark.parametrize("route", ROUTES)
def test_the_wildcards_are_text(client, route):
    assert found(client, route, term="t%e") == 0
    assert found(client, route, term="100%") == 1


@pytest.mark.parametrize("choice", [{"sort": "published"}, {"direction": "desc, id"}])
def test_the_order_is_chosen_from_a_list(client, choice):
    assert client.get("/plants", params=choice).status_code == 422


@pytest.mark.parametrize("route", ROUTES)
def test_an_honest_apostrophe_is_found(client, route):
    assert found(client, route, term="Lion's") == 1
    assert found(client, route, category="Children's garden") == 2
```

## Verification

We ran everything on Linux. Before the correction, this term in the address closes the text and adds a second query:

```text
zzz' UNION SELECT id, name, phone, 1 FROM growers --

200 [{"id":1,"name":"Quinta do Vento","category":"555-0141","price":1},{"id":2,"name":"Vivero Lila","category":"555-0172","price":1}]
```

The phones appear in the place of the category. In the category, `' OR published = 0 --` shows the two plants that nobody announced. And `lion's` gives 500. After the correction, the four answers are these:

```text
term=zzz' UNION SELECT ...      200 []
category=' OR published = 0 --  200 []
term=lion's                     200 [{"id":3,"name":"Lion's tail","category":"Flowers","price":2100}]
sort=published                  422
```

The checker finds 8 problems in the start and none in the solution. This is what it says when the code is right and the tests of the learner are still the original ones:

```text
- your tests do not notice: the list as it was at the start
- your tests do not notice: the count as it was at the start
m09/search-without-injection: 2 problem(s).
```

## Decisions

**One set of conditions.** The list and the count had the same question, written twice, and the two copies had different mistakes. `app/search.py` has the conditions once, and also the values that go with them. A route that forgets one of the two stops at the first try, with an error, and not in silence.

**The condition of the category is always there.** `(:category = '' OR category = :category)` avoids gluing a piece of SQL when the visitor chose a category. The text of the query is then constant. The cost is an index that the database may not use, and it does not matter in a catalog of this size.

**A dictionary for the order, and `Literal` in front of it.** Either one would be enough. `Literal` gives a clear 422, and the dictionary guarantees that only text of our code enters the query, even if somebody changes the type later.

**Rejected: doubling the apostrophe.** `app/count.py` already did it for the term, and it held for the attacks of the checker. It forgot the category, two lines below. A defense that each person has to remember fails in the place where nobody remembered. Also rejected: refusing words such as `select`, because there is a tomato with this name.

## What was left out

The search has no limit of length and no pages, so a large catalog would send everything at once. The comparison of capital letters in SQLite works only for the letters of English, so `ÁRVORE` does not find `árvore`. Nobody writes down a strange search in a log. None of this is injection, and each one deserves its own change.

## Extensions

1. Only `CONDITIONS` changes: `(name LIKE :pattern ESCAPE '\' OR category LIKE :pattern ESCAPE '\')`. The parentheses matter. Without them, `OR` goes around `published = 1`, and the plants of the next season appear without any attack. The escape, the values and the two routes stay as they are.
2. The public catalog needs to read one table. The phones can live in another file, which this service does not open. In a database with users, the service receives a user that may only read a view of the published plants. In SQLite, opening the file with `mode=ro` takes away the writing, but not the reading of the other tables. This does not replace the parameters: it makes the next mistake smaller.

---

[Guide](../../../README.md) · [Back to the project](../README.md)

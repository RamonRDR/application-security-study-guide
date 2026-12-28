# Búsqueda sin inyección: solución

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Archivos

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

## Verificación

Ejecutamos todo en Linux. Antes de la corrección, este término en la dirección cierra el texto y añade una segunda consulta:

```text
zzz' UNION SELECT id, name, phone, 1 FROM growers --

200 [{"id":1,"name":"Quinta do Vento","category":"555-0141","price":1},{"id":2,"name":"Vivero Lila","category":"555-0172","price":1}]
```

Los teléfonos aparecen en el lugar de la categoría. En la categoría, `' OR published = 0 --` muestra las dos plantas que nadie anunció. Y `lion's` da 500. Después de la corrección, las cuatro respuestas son estas:

```text
term=zzz' UNION SELECT ...      200 []
category=' OR published = 0 --  200 []
term=lion's                     200 [{"id":3,"name":"Lion's tail","category":"Flowers","price":2100}]
sort=published                  422
```

El verificador encuentra 8 problemas en el inicio y ninguno en la solución. Esto es lo que dice cuando el código está bien y las pruebas del estudiante todavía son las originales:

```text
- your tests do not notice: the list as it was at the start
- your tests do not notice: the count as it was at the start
m09/search-without-injection: 2 problem(s).
```

## Decisiones

**Un solo conjunto de condiciones.** La lista y el conteo tenían la misma pregunta, escrita dos veces, y las dos copias tenían errores diferentes. `app/search.py` tiene las condiciones una vez, y también los valores que van con ellas. Una ruta que olvida uno de los dos se detiene en el primer intento, con un error, y no en silencio.

**La condición de la categoría siempre está.** `(:category = '' OR category = :category)` evita pegar un trozo de SQL cuando el visitante eligió una categoría. El texto de la consulta queda constante. El costo es un índice que la base de datos quizá no use, y no importa en un catálogo de este tamaño.

**Un diccionario para el orden, y `Literal` delante de él.** Uno de los dos bastaría. `Literal` da un 422 claro, y el diccionario garantiza que solo texto de nuestro código entra en la consulta, aunque alguien cambie el tipo después.

**Rechazado: duplicar el apóstrofo.** `app/count.py` ya lo hacía con el término, y resistió los ataques del verificador. Olvidó la categoría, dos líneas más abajo. Una defensa que cada persona tiene que recordar falla en el lugar en que nadie la recordó. También rechazado: negar palabras como `select`, porque hay un tomate con ese nombre.

## Lo que quedó fuera

La búsqueda no tiene límite de longitud ni páginas, así que un catálogo grande enviaría todo de una vez. La comparación de mayúsculas en SQLite funciona solo para las letras del inglés, así que `ÁRVORE` no encuentra `árvore`. Nadie anota una búsqueda extraña en un log. Nada de esto es inyección, y cada uno merece su propio cambio.

## Extensiones

1. Solo cambia `CONDITIONS`: `(name LIKE :pattern ESCAPE '\' OR category LIKE :pattern ESCAPE '\')`. Los paréntesis importan. Sin ellos, el `OR` rodea `published = 1`, y las plantas de la próxima temporada aparecen sin ningún ataque. El escape, los valores y las dos rutas quedan como están.
2. El catálogo público necesita leer una tabla. Los teléfonos pueden estar en otro archivo, que este servicio no abre. En una base de datos con usuarios, el servicio recibe un usuario que solo puede leer una vista de las plantas publicadas. En SQLite, abrir el archivo con `mode=ro` quita la escritura, pero no la lectura de las otras tablas. Esto no reemplaza los parámetros: hace más pequeño el próximo error.

---

[Guía](../../../docs/localized/README.es.md) · [Volver al proyecto](../README.es.md)

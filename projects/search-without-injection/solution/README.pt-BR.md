# Busca sem injeção: solução

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Arquivos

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

## Verificação

Executamos tudo no Linux. Antes da correção, este termo no endereço fecha o texto e acrescenta uma segunda consulta:

```text
zzz' UNION SELECT id, name, phone, 1 FROM growers --

200 [{"id":1,"name":"Quinta do Vento","category":"555-0141","price":1},{"id":2,"name":"Vivero Lila","category":"555-0172","price":1}]
```

Os telefones aparecem no lugar da categoria. Na categoria, `' OR published = 0 --` mostra as duas plantas que ninguém anunciou. E `lion's` dá 500. Depois da correção, as quatro respostas são estas:

```text
term=zzz' UNION SELECT ...      200 []
category=' OR published = 0 --  200 []
term=lion's                     200 [{"id":3,"name":"Lion's tail","category":"Flowers","price":2100}]
sort=published                  422
```

O verificador encontra 8 problemas no início e nenhum na solução. Isto é o que ele diz quando o código está certo e os testes do aluno ainda são os originais:

```text
- your tests do not notice: the list as it was at the start
- your tests do not notice: the count as it was at the start
m09/search-without-injection: 2 problem(s).
```

## Decisões

**Um só conjunto de condições.** A lista e a contagem tinham a mesma pergunta, escrita duas vezes, e as duas cópias tinham erros diferentes. O `app/search.py` tem as condições uma vez, e também os valores que vão com elas. Uma rota que esquece um dos dois para na primeira tentativa, com um erro, e não em silêncio.

**A condição da categoria está sempre lá.** `(:category = '' OR category = :category)` evita colar um pedaço de SQL quando o visitante escolheu uma categoria. O texto da consulta fica constante. O custo é um índice que o banco talvez não use, e isso não importa em um catálogo deste tamanho.

**Um dicionário para a ordem, e `Literal` na frente dele.** Um dos dois já bastaria. `Literal` dá um 422 claro, e o dicionário garante que só texto do nosso código entra na consulta, mesmo se alguém mudar o tipo depois.

**Rejeitado: dobrar o apóstrofo.** O `app/count.py` já fazia isso com o termo, e aguentou os ataques do verificador. Esqueceu a categoria, duas linhas abaixo. Uma defesa que cada pessoa precisa lembrar falha no lugar em que ninguém lembrou. Também rejeitado: recusar palavras como `select`, porque há um tomate com esse nome.

## O que ficou de fora

A busca não tem limite de tamanho nem páginas, então um catálogo grande enviaria tudo de uma vez. A comparação de maiúsculas no SQLite funciona só para as letras do inglês, então `ÁRVORE` não encontra `árvore`. Ninguém anota uma busca estranha em um log. Nada disso é injeção, e cada um merece a sua própria mudança.

## Extensões

1. Só `CONDITIONS` muda: `(name LIKE :pattern ESCAPE '\' OR category LIKE :pattern ESCAPE '\')`. Os parênteses importam. Sem eles, o `OR` contorna `published = 1`, e as plantas da próxima estação aparecem sem nenhum ataque. O escape, os valores e as duas rotas ficam como estão.
2. O catálogo público precisa ler uma tabela. Os telefones podem ficar em outro arquivo, que este serviço não abre. Em um banco com usuários, o serviço recebe um usuário que só pode ler uma visão das plantas publicadas. No SQLite, abrir o arquivo com `mode=ro` tira a escrita, mas não a leitura das outras tabelas. Isso não substitui os parâmetros: deixa o próximo erro menor.

---

[Guia](../../../docs/localized/README.pt-BR.md) · [Voltar para o projeto](../README.pt-BR.md)

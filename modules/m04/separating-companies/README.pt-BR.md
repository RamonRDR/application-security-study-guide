# Separar as empresas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Colocar a empresa em toda consulta, de modo que seja difícil esquecê-la

## Pré-requisitos

[Campos que ninguém deveria enviar](../fields-nobody-should-send/README.pt-BR.md).

## Conceitos

O seu portal está certo hoje. Toda consulta sobre pedidos tem a regra da empresa, ou passa antes por `find_order`. Quantas pessoas precisam se lembrar disso? Todas, em cada função nova, para sempre. Um `WHERE` esquecido mostra os pedidos de um fornecedor a outro, e a página parece normal.

Quando vários clientes dividem um sistema e um banco, cada cliente costuma ser chamado de tenant (inquilino). A defesa é mudar a pergunta. Em vez de "lembrei da empresa?", torne difícil consultar sem ela:

1. **Um arquivo tem as consultas.** Só `app/store.py` cita a tabela de pedidos.
2. **Um objeto que sabe quem pergunta.** Para ler um pedido, uma função recebe `Orders`, criado com a pessoa da sessão. Não há como criá-lo sem uma pessoa.
3. **Um teste que vigia a fronteira.** Ele falha quando outro arquivo cita a tabela.

Alguns trabalhos não têm empresa: o sistema de contabilidade lê tudo, e a transportadora muda qualquer pedido. Esses dois ganham funções próprias, com nomes que dizem isso. Uma exceção com nome é fácil de achar em uma revisão.

O custo é mais uma camada, e consultas longe das páginas que as usam. Alguns bancos também aplicam a regra por conta própria: o PostgreSQL tem [políticas de segurança por linha](https://www.postgresql.org/docs/current/ddl-rowsecurity.html). O SQLite não as tem, e lá o dono da tabela normalmente passa por cima da regra, então elas também pedem cuidado.

## Exemplos

Primeiro o teste da fronteira, em `tests/test_security.py`, com os dois imports no topo:

```python
import re
from pathlib import Path


def test_only_two_files_name_the_table_of_orders():
    names = {path.name for path in Path("app").glob("*.py")
             if re.search(r"(FROM|JOIN|INTO|UPDATE) orders\b", path.read_text(encoding="utf-8"))}
    assert names == {"store.py", "database.py"}
```

`database.py` cria os dados da prática, então continua. Crie `app/store.py`:

```python
"""The only file that reads and changes orders for a person. The company is part of each query."""
import re
import sqlite3
from typing import Annotated

from fastapi import Depends, HTTPException

from app.access import Database, Person

# The name of a column cannot be a parameter, so the visitor chooses a key and the code has the SQL.
SORTS = {"number": "id", "item": "item, id", "price": "price, id"}


def as_text(search: str) -> str:
    """In LIKE, % and _ are wildcards. The backslash turns them into common characters."""
    return re.sub(r"([\\%_])", r"\\\1", search)


class Orders:
    """The orders that one person may reach: all of them for the staff, and one company for a supplier."""

    def __init__(self, db: Database, person: Person) -> None:
        self.db = db
        self.rule = "1 = 1" if person["role"] == "staff" else "company = :company"
        self.company = person["company"]

    def find(self, order_id: int) -> sqlite3.Row:
        """An order of another company gets the same answer as an order that does not exist."""
        order = self.db.execute(f"SELECT * FROM orders WHERE {self.rule} AND id = :id",
                                {"company": self.company, "id": order_id}).fetchone()
        if order is None:
            raise HTTPException(404, "No such order")
        return order

    def search(self, text: str, sort: str) -> list[sqlite3.Row]:
        query = f"SELECT * FROM orders WHERE {self.rule} AND item LIKE :text ESCAPE '\\' ORDER BY {SORTS[sort]}"
        return self.db.execute(query, {"company": self.company, "text": f"%{as_text(text)}%"}).fetchall()

    def change_price(self, order_id: int, price: int) -> None:
        if self.find(order_id)["status"] != "open":
            raise HTTPException(409, "The price was already approved")
        self.db.execute(f"UPDATE orders SET price = :price WHERE {self.rule} AND id = :id",
                        {"company": self.company, "id": order_id, "price": price})

    def approve(self, order_id: int) -> None:
        self.find(order_id)
        self.db.execute(f"UPDATE orders SET status = 'approved' WHERE {self.rule} AND id = :id",
                        {"company": self.company, "id": order_id})


MyOrders = Annotated[Orders, Depends(Orders)]


def every_order(db: sqlite3.Connection) -> list[sqlite3.Row]:
    """For the accounting system, which has no company. The columns are listed, so a new one does not leave."""
    return db.execute("SELECT id, company, item, price, status FROM orders ORDER BY id").fetchall()


def record_delivery(db: sqlite3.Connection, order_id: int, status: str) -> None:
    """For the carrier, which has no company either."""
    db.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))
```

`Depends(Orders)` diz ao FastAPI para criar o objeto a cada requisição, com a conexão e a pessoa. O pedaço de SQL em `self.rule` é um de dois textos do código, e a empresa viaja como parâmetro.

Em `app/orders.py`, apague `SORTS`, `as_text` e `find_order`, com o `import sqlite3`. Importe os nomes novos e substitua três funções:

```python
from app.store import SORTS, MyOrders


@router.get("/orders", response_class=HTMLResponse)
def orders(request: Request, mine: MyOrders, person: Person,
           search: Annotated[str, Query(max_length=100)] = "",
           sort: Literal["number", "item", "price"] = "number") -> Response:
    return pages.TemplateResponse(request, "orders.html", {
        "person": person, "orders": mine.search(search, sort), "search": search, "sort": sort, "sorts": SORTS})


@router.post("/orders/{order_id}/price")
def change_price(mine: MyOrders, person: Person, order_id: OrderId, price: Annotated[int, Form(ge=1, le=10**9)]) -> Response:
    if person["role"] != "supplier":
        raise HTTPException(403, "Only the supplier changes the price")
    mine.change_price(order_id, price)
    return go_to(f"/orders/{order_id}")


@router.post("/orders/{order_id}/approval")
def approve(mine: MyOrders, person: Person, order_id: OrderId) -> Response:
    if person["role"] != "staff":
        raise HTTPException(403, "Only the staff approves")
    mine.approve(order_id)
    return go_to(f"/orders/{order_id}")
```

Nas outras quatro, `order_page`, `comment`, `add_document` e `read_document`, faça duas mudanças pequenas. Acrescente o parâmetro `mine: MyOrders` depois do primeiro e escreva `mine.find(order_id)` no lugar de `find_order(db, order_id, person)`:

```python
@router.post("/orders/{order_id}/comments")
def comment(db: Database, mine: MyOrders, person: Person, order_id: OrderId, text: Annotated[str, Form(max_length=1000)]) -> Response:
    mine.find(order_id)
```

Faça o mesmo em `tracking`, em `app/partners.py`. Ali, o import de `find_order` some, e os dois sistemas usam as funções próprias:

```python
from app.orders import OrderId
from app.store import MyOrders, every_order, record_delivery

# The last line of feed:
    return [dict(row) for row in every_order(db)]

# In delivery, in the place of db.execute:
    record_delivery(db, notice.order, notice.status)
```

Execute os testes e pergunte ao verificador sobre `order-of-another-company`.

## Resultados esperados

Antes da mudança, o teste da fronteira cita os arquivos que escrevem as próprias consultas (saída encurtada):

```text
E         Extra items in the left set:
E         'partners.py'
E         'orders.py'
```

Depois dela, todos os testes passam, e nenhum teste antigo mudou. Esse é o melhor sinal de que você moveu o código e manteve o comportamento.

## Erros comuns

Escrever a regra ao contrário, `if person["role"] == "supplier"` para a empresa e tudo para o resto: um papel novo já começa vendo tudo. Dar a `Orders` um parâmetro como `company=None` para os casos especiais: um dia alguém o esquece, e `None` quer dizer todo mundo. Filtrar em Python depois de ler todas as linhas: a página fica certa, e o total, as páginas de uma lista e a próxima função, não.

## Segurança

Dados de um cliente mostrados a outro são um incidente, mesmo quando ninguém atacou. Se achar isso em um sistema real, guarde pouca evidência, não abra mais registros para "medir" o problema e avise o dono.

## Atividade guiada

1. A Nortefrio quer mostrar quantos comentários há nos pedidos que uma pessoa pode ver. A tabela `comments` não tem empresa. Escreva o método `count_comments` de `Orders`, e um teste com as três pessoas, depois que o Bruno comenta o pedido 3 dele.
2. Quais destas linhas, escritas em `app/people.py`, o teste da fronteira percebe? Decida antes de experimentar. O que você conclui do resultado?

```python
db.execute("DELETE FROM orders")
db.execute("select * from orders")
db.execute(f"SELECT * FROM {table}")
db.execute("SELECT * FROM comments, orders")
```

3. A Nortefrio contrata uma auditoria, e a pessoa responsável precisa ler os pedidos de duas empresas, Serra Azul e Vale Verde, e de nenhuma outra. O papel `auditor` ainda não existe. Com o código de hoje, o que uma pessoa com esse papel e a empresa `Nortefrio` veria? Descreva a mudança que você faria, e onde.

Compare com a [resposta](../answers/README.pt-BR.md#separar-as-empresas).

## Resumo

Ponha as consultas de uma tabela compartilhada em um só lugar e dê às funções um objeto que já sabe quem pergunta. Deixe a visão menor como padrão, dê nomes às exceções e mantenha um teste na fronteira.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Campos que ninguém deveria enviar](../fields-nobody-should-send/README.pt-BR.md) · [Próxima: Um só lugar para decidir](../one-place-to-decide/README.pt-BR.md)

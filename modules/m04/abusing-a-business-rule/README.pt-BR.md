# Abusar de uma regra de negócio

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Encontrar uma requisição válida que quebra o negócio e proteger cada mudança de estado

## Pré-requisitos

[Um só lugar para decidir](../one-place-to-decide/README.pt-BR.md).

## Conceitos

A Carla abre o pedido 2 e vê 3500 centavos. Enquanto ela lê, a Ana muda o preço para 9900. A Carla aperta "Approve". O portal aprova 9900. Todos tinham login, cada pessoa usou uma função do próprio papel, o pedido era o certo e todo campo era válido. Nenhuma conferência deste módulo vê um problema, e a Nortefrio paga quase três vezes o que aceitou.

Isso é o abuso de uma regra de negócio. Uma ferramenta não o acha, porque não sabe o que o negócio prometeu. Você o acha perguntando, para cada ação:

- **Em que estado?** Pode acontecer cedo demais, tarde demais ou para trás?
- **O que a pessoa viu?** Ainda é verdade quando a requisição chega?
- **Quantas vezes?** E se a mesma requisição vier duas vezes, ou mil?
- **Quanto?** O que significam aqui o zero, um número negativo ou um enorme?

Para a primeira pergunta, escreva os estados de um pedido e os únicos caminhos entre eles:

| Estado novo | Vem de | Quem |
|---|---|---|
| `approved` | `open` | Os funcionários, com o preço que viram |
| `sent` | `approved` | A transportadora |
| `delivered` | `approved` ou `sent` | A transportadora |

Nada volta, e o que não está na tabela é recusado. O último detalhe é o tempo. "Ler o estado e depois mudar" são dois passos, e algo pode acontecer entre eles. Um comando faz os dois: `UPDATE ... WHERE status = 'open'` muda a linha só se o estado ainda for esse, e `rowcount` diz se mudou alguma.

## Exemplos

As duas histórias como testes, em `tests/test_security.py`:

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

O formulário da aprovação agora leva o preço que a Carla vê. Em `app/templates/order.html`:

```html
<form method="post" action="/orders/{{ order.id }}/approval">
  <input type="hidden" name="price" value="{{ order.price }}"> <button>Approve {{ order.price }} cents</button>
</form>
```

Em `app/orders.py`:

```python
@router.post("/orders/{order_id}/approval")
def approve(mine: MyOrders, order_id: OrderId, price: Annotated[int, Form(ge=1, le=10**9)]) -> Response:
    mine.approve(order_id, price)
    return go_to(f"/orders/{order_id}")
```

Em `app/store.py`, importe `Any`, acrescente a tabela dos estados abaixo de `SORTS` e substitua os métodos `change_price` e `approve`:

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

E a função da transportadora, no fim do mesmo arquivo:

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

Um teste antigo precisa mudar com a regra. Em `test_only_the_staff_approves`, a última linha envia o preço:

```python
    assert "3500 cents, approved" in carla.post("/orders/2/approval", data={"price": "3500"}).text
```

## Resultados esperados

Antes da correção, os dois testes falham. O segundo mostra que a transportadora pode entregar um pedido que ninguém aprovou, e até um que não existe:

```text
E       AssertionError: assert 200 == 409
E       assert [200, 200, 200] == [409, 409, 409]
```

Depois dela, todos os testes passam. Este também é o momento de conferir o módulo inteiro:

```bash
python ../application-security-study-guide/practice/check.py M04
```

```text
4 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

O verificador não conhece a história da Carla. Ele também aceitava o seu portal antes desta aula.

## Erros comuns

Acreditar no preço escondido: o portal nunca o salva. Só o compara com o preço da tabela, então um valor alterado termina em recusa. Esquecer o `rowcount`: o comando não muda nada, e a página diz que deu tudo certo. Listar os passos proibidos, "não de `delivered` para `sent`": a lista nunca fica completa. Conferir só na página, escondendo o botão de um pedido aprovado: essa você já conhece.

## Segurança

Em uma loja real, "testar" um desconto duas vezes ou pedir uma quantidade negativa é fraude, mesmo que a página aceite. Relate com o menor exemplo, em um ambiente de testes e com permissão.

## Atividade guiada

1. Este teste põe uma aprovação exatamente entre os dois passos. Preveja o resultado com o `change_price` de [Separar as empresas](../separating-companies/README.pt-BR.md) e com o novo. Depois execute com os dois.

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

2. Para cada função nova da Nortefrio, escreva uma requisição válida que quebra o negócio, a regra que faltava e onde conferi-la: (a) um cupom de 10% para o primeiro pedido de um fornecedor, digitado no formulário de um pedido; (b) um formulário que devolve caixas, com os campos `order` e `quantity`; (c) reservas gratuitas da doca de descarga, de uma hora cada.
3. Um fornecedor quer cancelar um pedido até ele sair. Acrescente o estado `canceled` à tabela desta aula. Que linha muda em `BEFORE`? Uma mudança de preço, uma aprovação ou uma entrega de um pedido cancelado precisa de código novo?

Compare com a [resposta](../answers/README.pt-BR.md#abusar-de-uma-regra-de-negócio).

## Resumo

Uma requisição válida ainda pode quebrar uma promessa. Escreva os estados e os caminhos entre eles, envie com uma aprovação o que a pessoa viu, e confira e mude em um só comando. Para cada função pergunte: em que estado, visto por quem, quantas vezes e quanto.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Um só lugar para decidir](../one-place-to-decide/README.pt-BR.md) · [Próxima: Testar cada papel](../testing-every-role/README.pt-BR.md)

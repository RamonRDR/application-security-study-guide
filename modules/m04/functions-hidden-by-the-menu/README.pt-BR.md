# Funções que só o menu esconde

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Proteger uma função no servidor, não só escondendo o link

## Pré-requisitos

[O pedido de outra pessoa](../the-order-of-someone-else/README.pt-BR.md).

## Conceitos

No M00 você fechou a página dos funcionários, que só o menu protegia. Era uma função. Como saber que não existe outra? E o que acontece no mês que vem, quando alguém acrescentar um botão "só para funcionários"?

Esconder um botão é bom para as pessoas: ninguém quer ver o que não pode usar. Não é uma defesa, porque a página é só uma sugestão. O visitante pode enviar qualquer requisição, com qualquer método, exista o botão ou não. No portal de hoje, `/docs` até mostra a lista de todos os endereços para um visitante sem login.

Então cada função tem duas partes. A página decide o que mostrar. O servidor decide o que permitir, na própria função. Para revisar um sistema, procure cada lugar em que uma página decide pelo papel e ache a conferência do servidor que combina com ele.

Que resposta dar? As duas recusas deste módulo são diferentes:

| Caso | Resposta | Por quê |
|---|---|---|
| Uma função que este papel não pode usar | 403 | A função é igual para todos e não é segredo |
| Um registro de outra empresa | 404 | Saber que o registro existe já é informação |

## Exemplos

Falta uma coisa no portal: ninguém aprova um pedido. Os pedidos 1 e 3 já vieram aprovados nos dados da prática. A Nortefrio pede um botão que só os funcionários veem. Um colega escreve. Em `app/templates/order.html`, ponha isto no lugar do formulário que muda o preço:

```html
{% if order.status == "open" and person.role == "supplier" %}
<form method="post" action="/orders/{{ order.id }}/price">
  <label>New price in cents <input name="price" type="number" min="1" required></label> <button>Change the price</button>
</form>
{% elif order.status == "open" %}
<form method="post" action="/orders/{{ order.id }}/approval"><button>Approve {{ order.price }} cents</button></form>
{% endif %}
```

E em `app/orders.py`, abaixo de `change_price`:

```python
@router.post("/orders/{order_id}/approval")
def approve(db: Database, person: Person, order_id: OrderId) -> Response:
    find_order(db, order_id, person)
    db.execute("UPDATE orders SET status = 'approved' WHERE id = ?", (order_id,))
    return go_to(f"/orders/{order_id}")
```

A página está certa para a Ana e para a Carla. Agora pergunte ao servidor, em `tests/test_security.py`:

```python
def test_only_the_staff_approves(log_in):
    ana, carla = log_in("ana"), log_in("carla")
    assert "/orders/2/approval" not in ana.get("/orders/2").text
    assert "/orders/2/approval" in carla.get("/orders/2").text
    assert ana.post("/orders/2/approval").status_code == 403
    assert "3500 cents, open" in ana.get("/orders/2").text
    assert "3500 cents, approved" in carla.post("/orders/2/approval").text
```

Depois de ver a falha, ponha a pergunta nas primeiras linhas de `approve`:

```python
    if person["role"] != "staff":
        raise HTTPException(403, "Only the staff approves")
```

Para achar os outros lugares em que uma página decide pelo papel, procure nos templates. No PowerShell o comando é o segundo, que não foi executado para esta aula:

```bash
grep -rn "person.role" app/templates
```

```powershell
Select-String -Path app/templates/*.html -Pattern "person.role"
```

## Resultados esperados

Sem a conferência, as duas primeiras linhas do teste passam, porque o botão está escondido, e a Ana aprova o próprio preço:

```text
>       assert ana.post("/orders/2/approval").status_code == 403
E       AssertionError: assert 200 == 403
```

Com ela, o teste passa. A busca acha três linhas:

```text
app/templates/profile.html:5:<p>{{ person.name }}, {{ person.company }}, {{ person.role }}</p>
app/templates/order.html:5:{% if order.status == "open" and person.role == "supplier" %}
app/templates/base.html:13:    {% if person.role == "staff" %}<a href="/staff/people">People</a>{% endif %}
```

A primeira só mostra um texto. A terceira é a página do M00, já protegida. A segunda esconde duas funções, e você protegeu uma delas.

## Erros comuns

Conferir o papel na função que mostra o formulário, e não na que o recebe: são duas requisições. Escolher um endereço difícil de adivinhar, como `/staff-7f3a`: ele está na página de quem pode usá-lo, e no histórico. Desativar o botão com JavaScript: ele roda no navegador do visitante. Trocar GET por POST: um formulário envia os dois.

## Segurança

Esta versão de `approve` ainda não olha o estado do pedido: um pedido entregue pode voltar para `approved`. Você vai consertar isso em [Abusar de uma regra de negócio](../abusing-a-business-rule/README.pt-BR.md). Quando deixar um buraco conhecido, escreva onde ele está e quando vai ser fechado.

## Atividade guiada

1. A página não mostra mais o formulário do preço para a Carla. Escreva o teste que pergunta ao servidor se ela ainda consegue mudar um preço, veja o resultado e corrija `change_price`. Por que os funcionários não devem ter esse poder?
2. Escolha 403 ou 404 para cada requisição e dê o motivo: (a) a Ana aprova o próprio pedido 2; (b) a Ana aprova o pedido 4, do Bruno; (c) a Carla abre o pedido 999; (d) o Bruno abre `/staff/people`; (e) a Ana lê um documento do pedido 3.
3. A busca nos templates não consegue achar todas as funções. Que endereços do portal não têm botão em nenhuma página? Como você os acharia?

Compare com a [resposta](../answers/README.pt-BR.md#funções-que-só-o-menu-esconde).

## Resumo

A página mostra, e o servidor permite. Para cada link ou botão que depende do papel, procure a conferência na função que recebe a requisição e escreva o teste que a envia sem o botão. Use 403 para uma função e 404 para um registro de outra pessoa.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: O pedido de outra pessoa](../the-order-of-someone-else/README.pt-BR.md) · [Próxima: Campos que ninguém deveria enviar](../fields-nobody-should-send/README.pt-BR.md)

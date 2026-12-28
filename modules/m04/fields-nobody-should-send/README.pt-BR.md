# Campos que ninguém deveria enviar

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Listar os campos que cada formulário pode mudar e os que cada resposta pode mostrar

## Pré-requisitos

[Funções que só o menu esconde](../functions-hidden-by-the-menu/README.pt-BR.md).

## Conceitos

A Ana pode abrir o perfil dela e pode salvá-lo. A função é certa para ela, e o registro também. Mas o formulário tem dois campos, telefone e saudação, e o servidor aceita quatro. Se ela acrescentar `role=staff` à requisição, todo o trabalho da última aula se perde: o portal pergunta o papel, e a Ana acabou de escrevê-lo.

`company` vale tanto quanto `role`. Com outra empresa, a Ana lê os pedidos do Bruno, e o novo `find_order` concorda com ela.

A causa é um atalho: "copie para o registro o que vier no formulário". É cômodo, e abre cada coluna nova da tabela sem que ninguém decida. O remédio é uma lista dos campos que este formulário pode mudar, escrita à mão.

O mesmo atalho existe na outra direção. `SELECT *` seguido de `dict(row)` envia todas as colunas para o outro lado. Hoje o feed mostra cinco campos inofensivos. No dia em que alguém acrescentar uma anotação interna aos pedidos, ela sai na próxima requisição. Então uma resposta também precisa da sua lista. O custo é mais uma linha para mudar a cada campo novo, e essa linha é o momento da decisão.

## Exemplos

Em `tests/test_requirements.py`, apague a segunda marca, `T5, waits for M04`, e a linha `import pytest`, que ninguém mais usa. Depois acrescente as duas direções a `tests/test_security.py`, com o import no topo:

```python
from app.database import connect


def test_the_profile_changes_two_fields(log_in):
    ana = log_in("ana")
    form = {"phone": "555-0199", "greeting": "Hi", "company": "Vale Verde", "name": "bruno", "id": "1"}
    page = ana.post("/profile", data=form).text
    assert "ana, Serra Azul, supplier" in page and "555-0199" in page
    assert "Wooden pallets" not in ana.get("/orders").text


def test_a_new_column_does_not_leave_by_the_feed(portal, visitor):
    db = connect(portal.state.folder)
    db.execute("ALTER TABLE orders ADD COLUMN staff_note TEXT DEFAULT 'pays late'")
    db.close()
    first = visitor.get("/feed/orders", headers={"X-Feed-Key": "practice-feed-key"}).json()[0]
    assert set(first) == {"id", "company", "item", "price", "status"}
```

Em `app/people.py`, os parâmetros da função viram a lista. Mude os imports, apague a linha de `LONGEST_GREETING` e substitua `change_profile`:

```python
from typing import Annotated

from fastapi import APIRouter, Form, HTTPException, Request


@router.post("/profile")
def change_profile(db: Database, person: Person, phone: Annotated[str, Form()],
                   greeting: Annotated[str, Form(max_length=200)]) -> Response:
    """These are the two fields that a person may change. Any other one in the form is ignored."""
    if not PHONE.fullmatch(phone):
        raise HTTPException(422, "The phone has digits, spaces and hyphens, such as 555-0100")
    db.execute("UPDATE people SET phone = ?, greeting = ? WHERE id = ?", (phone, greeting, person["id"]))
    return go_to("/profile")
```

Em `app/partners.py`, substitua a última linha de `feed`:

```python
    return [dict(row) for row in db.execute("SELECT id, company, item, price, status FROM orders ORDER BY id")]
```

Execute os testes e pergunte ao verificador sobre `role-changed-by-the-profile`.

## Resultados esperados

Antes da correção, três testes falham. O do feed mostra o que sairia:

```text
E         Extra items in the left set:
E         'staff_note'
```

Depois dela, esses três passam, e o verificador não acha problema. Mas um teste mais antigo agora falha:

```text
FAILED tests/test_security.py::test_the_greeting_does_not_run - assert '{{ 11...
```

O formulário tem dois campos, e agora os dois são obrigatórios, como na página. Aquele teste envia só um. A primeira atividade o conserta e procura outros que não ficaram vermelhos.

## Erros comuns

Tirar só o `role` da lista: `company` continua, e o verificador diz `the attack still works`. Uma lista de campos proibidos, "tudo menos o papel": a próxima coluna fica aberta de novo. Esconder o campo, ou deixá-lo `readonly` na página: a página é uma sugestão. Entregar a linha inteira a uma resposta e confiar que a tela mostra menos: quem lê a resposta vê tudo.

## Segurança

A prova muda só a Ana, em uma pasta temporária do teste. Em um sistema real, não "experimente" virar administrador para ver se funciona: você teria poder sobre os dados de outras pessoas, e um registro de que o tomou.

## Atividade guiada

1. Nos seus testes, procure `post("/profile"`. Conserte o teste que falhou. Depois ache os testes que ainda passam, mas recebem 422 por um motivo novo, um campo que falta, e não provam mais o que o nome diz. Como provar que eles ficaram inúteis?
2. O portal ignora um campo desconhecido. O FastAPI também pode [recusar o formulário](https://fastapi.tiangolo.com/tutorial/request-form-models/) que tem um. Dê uma vantagem e um custo de recusar. O que você escolheria para este formulário, e para um programa que envia pedidos?
3. Faça uma tabela com as colunas `name`, `company`, `role`, `phone`, `password` e `second_factor` de `people`. Para cada uma, diga quem pode mudá-la, por qual caminho, e em que páginas ela pode aparecer.

Compare com a [resposta](../answers/README.pt-BR.md#campos-que-ninguém-deveria-enviar).

## Resumo

Escreva a lista de campos que um formulário pode mudar e a lista que uma resposta pode mostrar. Não copie um formulário para um registro, nem um registro para uma resposta. Quando um formulário muda, leia de novo os testes antigos: uma recusa pelo motivo errado também fica verde.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Funções que só o menu esconde](../functions-hidden-by-the-menu/README.pt-BR.md) · [Próxima: Separar as empresas](../separating-companies/README.pt-BR.md)

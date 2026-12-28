# Testar cada papel

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Gerar os testes a partir de uma tabela de papéis e rotas e perceber uma rota nova sem regra

## Pré-requisitos

[Abusar de uma regra de negócio](../abusing-a-business-rule/README.pt-BR.md). Opcional: [testar autenticação](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m07/testing-auth/README.pt-BR.md) no guia de FastAPI.

## Conceitos

A política tem 28 regras, e há três tipos de visitante: ninguém, um fornecedor e os funcionários. São 84 perguntas, e os seus testes fazem só algumas. Ninguém escreve as outras à mão, e uma regra trocada por engano, de `STAFF` para `PEOPLE`, é uma palavra em um arquivo longo.

A ideia é escrever uma tabela e deixar o pytest fazer os testes. Cada linha tem um endereço e a resposta que cada papel deve receber. Duas decisões tornam a tabela útil:

- **Ela é escrita à mão.** Se o teste tirasse as regras de `policy.py`, compararia o arquivo com ele mesmo. Uma regra errada viraria uma expectativa errada, e o teste ficaria verde.
- **Outro teste procura o que falta.** Ele pede à aplicação a lista real de endereços e a compara com a tabela e com a política. Um endereço novo o faz falhar, até alguém decidir quem pode usá-lo.

O custo: uma mudança de regra é escrita duas vezes. Aqui a repetição é a defesa, porque um engano teria que acontecer do mesmo jeito em dois lugares.

## Exemplos

Crie `tests/test_access.py`, com só quatro endereços por enquanto:

```python
import pytest
from fastapi.routing import iter_route_contexts

from app import policy

# The door opened. What the function did with an empty request does not matter here.
OPEN = {200, 404, 422}
ALL = {"nobody": OPEN, "ana": OPEN, "carla": OPEN}
PEOPLE = {"nobody": {401}, "ana": OPEN, "carla": OPEN}
TABLE = [
    ("GET", "/health", ALL),
    ("GET", "/orders", PEOPLE),
    ("GET", "/staff/people", {"nobody": {401}, "ana": {403}, "carla": OPEN}),
    ("GET", "/feed/orders", {"nobody": {401}, "ana": {401}, "carla": {401}}),
]


@pytest.mark.parametrize("who", ["nobody", "ana", "carla"])
@pytest.mark.parametrize("method, path, expected", TABLE, ids=[f"{method} {path}" for method, path, _ in TABLE])
def test_every_role_on_every_address(visitor, log_in, method, path, expected, who):
    browser = visitor if who == "nobody" else log_in(who)
    assert browser.request(method, path.replace("{order_id}", "2")).status_code in expected[who]


def test_no_address_is_missing_from_the_table(portal):
    found = {(method, route.path) for route in iter_route_contexts(portal.routes) for method in route.methods or ()}
    assert found == {(method, path) for method, path, _ in TABLE}
    assert {f"{method} {path}" for method, path in found} == set(policy.RULES)
```

A linha do feed parece estranha. Nenhum papel entra, nem os funcionários, porque esse endereço pede uma chave, e uma pessoa não a tem.

`iter_route_contexts` dá os endereços reais, inclusive os que vêm de routers. O FastAPI [a acrescentou](https://github.com/fastapi/fastapi/pull/15785) para programas que precisam dessa lista, porque a estrutura de `routes` é um detalhe interno. Não achamos uma página sobre ela na documentação principal, então ela pode mudar: se uma atualização do FastAPI quebrar este teste, olhe primeiro ali.

```bash
python -m pytest -q tests/test_access.py
```

## Resultados esperados

Quatro linhas viraram doze testes, e eles passam. O outro teste cita os endereços sem linha (saída encurtada):

```text
E         Extra items in the left set:
E         ('POST', '/orders/{order_id}/price')
E         ('POST', '/webhooks/deliveries')
E         ('GET', '/profile')
1 failed, 12 passed in 0.31s
```

A primeira atividade completa a tabela. O arquivo da etapa, com a tabela inteira e mais alguns testes, executou 94 testes em cerca de 2 segundos na nossa máquina.

## Erros comuns

Esperar exatamente 200 em tudo: um formulário vazio recebe 422, e o teste falaria do formulário e não da porta. Aceitar "qualquer coisa menos 403": um 500 passaria. Preencher a tabela copiando o que o portal responde: você anota as falhas como se fossem regras. Achar que esta tabela basta: ela usa um pedido da empresa da Ana, então não diz nada sobre os pedidos do Bruno.

## Segurança

Estes testes enviam toda requisição a todo endereço, inclusive aos que mudam dados. Isso é seguro porque cada teste tem a própria pasta temporária. Nunca aponte uma tabela assim para um sistema em uso, nem para o seu: uma das linhas encerra sessões, e outra aprova um pedido.

## Atividade guiada

1. Complete a tabela, até `test_no_address_is_missing_from_the_table` passar. Decida cada linha pelo que a Nortefrio quer, sem abrir `policy.py`. Quando um teste falhar, pergunte primeiro qual lado está errado. Depois compare com a etapa e fique com o arquivo dela, que também tem os campos e os estados:

```bash
cp ../application-security-study-guide/stockgate/0.4/tests/test_access.py tests/
python -m pytest -q
```

2. Para cada engano, preveja que teste o percebe e depois experimente: (a) a regra de `GET /staff/people` vira `PEOPLE`; (b) alguém cria `GET /staff/export`, com os telefones, e dá a ele a regra `PEOPLE` na política; (c) em `app/store.py`, a regra do fornecedor vira `1 = 1`.
3. A Nortefrio quer um papel `auditor`, que lê todos os pedidos e não muda nada. Antes de qualquer código, escreva a lista do que muda: na tabela de testes, na política, em `Orders` e nas páginas. Que engano seria o mais perigoso?

Compare com a [resposta](../answers/README.pt-BR.md#testar-cada-papel).

## Resumo

Escreva à mão uma tabela de papéis e endereços, deixe-a gerar os testes e acrescente um teste que a compara com os endereços reais. Assim, uma função nova começa com um teste vermelho e uma decisão. A empresa, os campos e os estados ainda precisam dos próprios testes.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Abusar de uma regra de negócio](../abusing-a-business-rule/README.pt-BR.md) · [Próxima: Revisar o controle de acesso](../reviewing-access-control/README.pt-BR.md)

# Um só lugar para decidir

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Levar as conferências de permissão espalhadas para uma política que recusa por padrão

## Pré-requisitos

[Separar as empresas](../separating-companies/README.pt-BR.md). Opcional: [scopes e papéis](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m06/scopes-and-roles/README.pt-BR.md) no guia de FastAPI.

## Conceitos

"Quem pode fazer o quê neste portal?" Hoje ninguém consegue responder sem ler todas as funções. Três delas têm um `if` sobre o papel, muitas só pedem um login ao receber `Person`, e algumas não pedem nada. `/health` está aberto de propósito, ou alguém esqueceu? O código não diz.

O problema é o padrão. Uma função nova sem nenhuma conferência fica aberta, então esquecer é abrir. Uma política inverte isso: uma tabela tem uma regra para cada endereço, uma função a lê antes de tudo, e um endereço que não está na tabela é recusado. Agora esquecer é fechar, e quem esqueceu percebe na primeira tentativa. O OWASP põe esta regra, negar por padrão, nos seus [conselhos sobre controle de acesso](https://top10.owasp.org/2025/A01_2025-Broken_Access_Control/).

A tabela responde a uma pergunta só: este tipo de pessoa pode usar este endereço? Três perguntas, três lugares:

| Pergunta | Lugar |
|---|---|
| Este papel pode usar este endereço? | `app/policy.py` |
| Que pedidos esta pessoa alcança? | `Orders`, em `app/store.py` |
| Que campos o formulário pode mudar? | Os parâmetros de cada função |

O custo: cada endereço novo precisa de uma linha em outro arquivo, e um erro em uma função agora afeta todas as páginas. Por isso esse arquivo é pequeno e tem muitos testes.

## Exemplos

A prova cria uma função que alguém esqueceu de proteger. Em `tests/test_security.py`:

```python
def test_an_address_without_a_rule_is_refused(portal, visitor, log_in):
    @portal.get("/new")
    def new():
        return "forgotten"

    assert visitor.get("/new").status_code == 401
    assert log_in("carla").get("/new").status_code == 403


def test_the_description_of_the_portal_is_off(visitor):
    assert [visitor.get(path).status_code for path in ("/docs", "/redoc", "/openapi.json")] == [404] * 3
```

A tabela tem 28 regras, então copie o arquivo e depois leia:

```bash
cp ../application-security-study-guide/stockgate/0.4/app/policy.py app/
```

Estas são três das regras e a função inteira que decide:

```python
    "GET /health": ANYONE,
    "GET /staff/people": STAFF,
    "GET /feed/orders": PARTNER,


def check_access(request: Request, db: Database) -> None:
    """Run before every function of the portal, because main.py gives it to the whole application."""
    rule = RULES.get(f"{request.method} {request.scope['route'].path}")
    if rule in (ANYONE, PARTNER):
        return
    person = sessions.find_person(db, request)
    if person is None:
        raise HTTPException(401, "Log in first")
    if rule is None or person["role"] not in rule:
        raise HTTPException(403, "You may not do this")
    request.state.person = person
```

`PARTNER` é só um aviso para quem lê: aquela função prova por conta própria quem está chamando. Agora conecte. A política precisa de `Database`, e `app/access.py` vai depender da política, então mova essa linha de `app/access.py` para o fim de `app/database.py`, com os imports:

```python
from typing import Annotated
from fastapi import Depends, Request

Database = Annotated[sqlite3.Connection, Depends(database, scope="function")]
```

Em `app/access.py`, importe-a e substitua `current_person`. Os outros arquivos podem continuar importando `Database` daqui:

```python
from app.database import Database, hash_password


def current_person(request: Request) -> sqlite3.Row:
    """The person that policy.py already accepted for this address."""
    return request.state.person
```

Em `app/main.py`, dê a função à [aplicação inteira](https://fastapi.tiangolo.com/tutorial/dependencies/global-dependencies/) e desligue as páginas que a descrevem:

```python
from fastapi import Depends, FastAPI, Request
from app.policy import check_access

    app = FastAPI(title="Stockgate", version=__version__, openapi_url=None, dependencies=[Depends(check_access)])
```

Por fim, apague os três `if person["role"]` antigos com o `raise` deles, em `staff_people`, `change_price` e `approve`. Os dois últimos não precisam mais do parâmetro `person`. Execute os testes.

## Resultados esperados

Antes da política, a função esquecida responde a todos:

```text
E       AssertionError: assert 200 == 401
```

Depois dela, os dois testes passam, e um do M02 falha, `test_an_error_keeps_its_details_in_the_log`:

```text
E       assert 401 == 500
```

Esta é a melhor prova da aula. Aquele teste cria o endereço `/broken`, e ninguém escreveu uma regra para ele, então a política fez o seu trabalho. Dê uma regra ao teste, que o `monkeypatch` retira no fim:

```python
from app import clock, policy


def test_an_error_keeps_its_details_in_the_log(portal, visitor, caplog, monkeypatch):
    monkeypatch.setitem(policy.RULES, "GET /broken", policy.ANYONE)
```

O resto dessa função continua igual. Agora tudo passa, e o verificador continua aceitando as duas falhas que você fechou.

## Erros comuns

Acrescentar "permita se não houver regra" para os testes passarem: isso traz de volta o padrão antigo. Comparar o texto do endereço, como `startswith("/staff")`: uma página nova dos funcionários em outro lugar escapa, e pequenas diferenças no texto também. A política usa a rota que o FastAPI já escolheu. Pôr a empresa nesta tabela: a regra precisaria do pedido, e não o tem.

## Segurança

Desligar `/docs` não é o que protege o portal: ainda dá para adivinhar os endereços, e agora cada um tem a sua regra. Isso só deixa de dar um mapa a estranhos. Se outras equipes precisam da descrição, mantenha-a, com uma regra que peça login.

## Atividade guiada

1. Alguém escreve `"GET /mail": ANYONE` por engano. Preveja o que recebe um visitante sem login, e o que recebe a Ana. Experimente, leia o log e desfaça.
2. Na tabela, ache as regras que você questionaria em uma revisão. Para cada uma, escreva por que está certa, ou o que você mudaria. Olhe pelo menos `POST /logout`, `POST /webhooks/deliveries` e `POST /orders/{order_id}/tracking`.
3. Um colega pede: "a Carla está de férias, então a Ana aprova os próprios pedidos esta semana", e propõe a regra `"POST /orders/{order_id}/approval": PEOPLE`. O que isso abre, e para quem? Proponha outro caminho.

Compare com a [resposta](../answers/README.pt-BR.md#um-só-lugar-para-decidir).

## Resumo

Escreva quem pode usar cada endereço em uma só tabela, leia-a antes de cada função e recuse o que não está lá. Assim, uma regra esquecida é uma porta fechada e uma reclamação, e não um vazamento. A tabela não conhece pedidos, então a pergunta da empresa continua em `Orders`.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Separar as empresas](../separating-companies/README.pt-BR.md) · [Próxima: Abusar de uma regra de negócio](../abusing-a-business-rule/README.pt-BR.md)

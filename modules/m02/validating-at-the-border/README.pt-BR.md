# Validar na fronteira

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Aceitar só a forma esperada e dizer o que a validação não resolve

## Pré-requisitos

[Dados que viram código](../data-that-becomes-code/README.pt-BR.md).

## Conceitos

A fronteira é o ponto em que um valor entra no seu código. **Validar** ali significa dizer que forma você aceita e recusar o resto antes de qualquer outra linha executar. Em uma API, a resposta comum para um valor na forma errada é 422.

Descreva o que é esperado, nunca o que é proibido:

- **Tipo e limites:** o número de um pedido é um inteiro de 1 até o maior que o banco guarda.
- **Escolhas fixas:** uma entrega é `sent` ou `delivered`. O portal já faz isso.
- **Formato:** um telefone tem dígitos, espaços e hífens.
- **Tamanho:** todo texto tem um máximo, até um texto livre.

A validação deixa as surpresas raras, e não barra injeções. `O'Brien` é um nome válido, e um comentário pode falar de `<b>`. Um texto pode ser válido e ainda perigoso para um interpretador. Só a separação da última aula resolve isso. O custo de uma regra rígida é uma pessoa real recusada por engano, então use regras rígidas para números e escolhas e regras generosas para nomes.

## Exemplos

Acrescente dois testes a `tests/test_security.py` e veja os dois falharem:

```python
def test_a_number_that_the_database_cannot_keep(log_in):
    assert log_in("ana").get("/orders/" + "9" * 30).status_code == 422


def test_the_phone_is_a_phone(log_in):
    ana = log_in("ana")
    for phone in ("call me", "555-0100\n", "", "5" * 21):
        assert ana.post("/profile", data={"phone": phone}).status_code == 422
    assert "555-0101" in ana.get("/profile").text
```

Em `app/orders.py`, acrescente `Path` e `Query` ao import e descreva o número uma vez, abaixo de `router`:

```python
from fastapi import APIRouter, Form, HTTPException, Path, Query, Request, UploadFile
```

```python
# The largest whole number that SQLite keeps. Anything outside these limits is refused with 422.
OrderId = Annotated[int, Path(ge=1, le=2**63 - 1)]
```

Depois troque `order_id: int` por `order_id: OrderId` nas cinco funções que têm rota. Deixe `find_order` como está: quem a chama é o código, não o visitante. Em `orders`, limite também a busca:

```python
def orders(request: Request, db: Database, person: Person,
           search: Annotated[str, Query(max_length=100)] = "") -> Response:
```

O perfil lê o formulário à mão, então confere à mão. Em `app/people.py`, `import re` no começo e depois:

```python
PHONE = re.compile(r"[0-9][0-9 -]{2,18}[0-9]")
```

E em `change_profile`, logo depois da linha que lê `form`:

```python
    if "phone" in form and not PHONE.fullmatch(str(form["phone"])):
        raise HTTPException(422, "The phone has digits, spaces and hyphens, such as 555-0100")
```

## Resultados esperados

Antes da mudança, o número terminava em um erro interno e o telefone era salvo:

```text
E       AssertionError: assert 500 == 422
E           AssertionError: assert 200 == 422
```

Depois dela, os dois testes passam. A conferência vem antes do laço que salva, então um formulário recusado não muda nada. `fullmatch` compara o texto inteiro. Com `match` e um `$` no fim, `555-0100` seguido de uma quebra de linha passaria, porque [no Python o `$` também aceita a posição antes de uma quebra de linha final](https://docs.python.org/3/library/re.html). E `[0-9]` aceita dez caracteres, enquanto `\d` aceita os dígitos de todos os alfabetos.

## Erros comuns

Confiar em `maxlength` ou `required` na página: eles ajudam quem digita, e um programa que envia a requisição nunca os vê. Cortar um texto longo em vez de recusar: a pessoa acredita que tudo foi salvo. Repetir os limites em cada função: um deles será esquecido, então dê um nome à regra.

## Segurança

O teste usa um número de 30 dígitos, porque isso basta para passar do limite. Não teste um limite de tamanho enviando gigabytes, nem para a sua própria máquina.

## Atividade guiada

1. Duas entradas ainda aceitam o número enorme, as duas em `app/partners.py`: o endereço de `tracking` e o JSON que a transportadora envia. Escreva um teste para a segunda e corrija as duas. Em um modelo do Pydantic, os limites ficam em `Field(ge=1, ...)`.
2. Escolha um tamanho máximo para a saudação e para um comentário, com um motivo. Teste e aplique.
3. Preveja: que falhas do M02 o verificador ainda acha depois disso tudo? Execute com `M02`.

Compare com a [resposta](../answers/README.pt-BR.md#validar-na-fronteira).

## Resumo

Na fronteira, diga que tipo, limites, escolhas, formato e tamanho você aceita, e recuse o resto com 422. Isso elimina muitas surpresas e nenhuma injeção: um texto válido ainda pode ser perigoso para o interpretador que o lê.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Dados que viram código](../data-that-becomes-code/README.pt-BR.md) · [Próxima: Injeção de SQL no portal](../sql-injection-in-the-portal/README.pt-BR.md)

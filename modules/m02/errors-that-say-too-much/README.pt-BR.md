# Erros que falam demais

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Dar ao visitante um erro curto e guardar os detalhes onde a equipe os encontra

## Pré-requisitos

[Expressões regulares lentas](../slow-regular-expressions/README.pt-BR.md) e as correções das aulas anteriores em `my-stockgate`.

## Conceitos

Quando o código quebra, duas pessoas precisam saber, e precisam de coisas diferentes. O visitante precisa saber que não funcionou e o que fazer. A equipe precisa da linha exata, da mensagem e da hora. O portal dá tudo ao visitante: nomes de arquivos, código, os pacotes usados e às vezes um pedaço de dado. Para um atacante, isso é um mapa grátis. É também assim que muitas injeções são encontradas, porque a página mostra a consulta que quebrou.

A correção tem duas metades:

- **Para o visitante:** uma frase curta e uma referência aleatória.
- **Para a equipe:** os detalhes no log, com a mesma referência. O visitante informa a referência, e a equipe acha a linha.

Isso vale só para erros que ninguém esperava. Uma resposta como "The price was already approved" foi escrita para o visitante e continua. Para um só formato de erro em uma API, veja [o contrato de erros](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m04/error-contract/README.pt-BR.md), que é opcional.

O log também é um texto com leitores, então a forma deste módulo volta. Se um valor do visitante tem uma quebra de linha, ele consegue escrever uma linha falsa. Com `%r`, o Python mostra a quebra como `\n`, e o registro fica em uma linha.

## Exemplos

Você precisa de um erro que sempre vai existir. Um teste pode acrescentar uma rota que quebra à própria cópia do portal:

```python
def test_an_error_keeps_its_details_in_the_log(portal, visitor, caplog):
    @portal.get("/broken")
    def broken():
        raise RuntimeError("the password of the database is wrong")

    answer = visitor.get("/broken")
    assert answer.status_code == 500
    assert "password" not in answer.text and "Traceback" not in answer.text
    assert "the password of the database is wrong" in caplog.text
```

Em `app/main.py`, troque `import traceback` por `import logging` e `import secrets`. Abaixo de `LOCAL_NAMES`, acrescente:

```python
log = logging.getLogger("stockgate")
```

E troque o que acontece depois de `except Exception:`, inclusive o comentário da falha:

```python
            # The visitor receives a reference, and the log keeps the details under it.
            reference = secrets.token_hex(4)
            log.exception("error %s in %s %r", reference, request.method, request.url.path)
            return PlainTextResponse(f"Something went wrong. Reference: {reference}", 500)
```

## Resultados esperados

Antes da correção, o teste falha porque a página tem a mensagem da senha. Depois dela, o teste passa. Este é um erro real do portal, um documento cujo nome tem 300 letras. O visitante recebe:

```text
Something went wrong. Reference: 7e931330
```

E o terminal do portal mostra, resumido e no Linux:

```text
error 7e931330 in POST '/orders/1/documents'
Traceback (most recent call last):
  ...
  File "/tmp/m02/my-stockgate/app/orders.py", line 81, in add_document
OSError: [Errno 36] File name too long: '/tmp/m02/my-stockgate/data/documents/1/aaaa...
```

A última linha tem a pasta do servidor e o nome escolhido pelo visitante. Os dois são úteis para a equipe, e nenhum deveria estar na página.

## Erros comuns

Mostrar só `str(error)`: aquela última linha é exatamente a mensagem do erro. Esconder o erro e não registrar: o atacante não aprende nada, e você também não. Responder 200 com "algo deu errado": os programas que chamam você acreditam que funcionou. Usar um número crescente como referência: ele conta quantos erros você teve.

## Segurança

O log é uma cópia dos seus dados que mais gente lê e que dura mais. Nunca escreva nele senhas, cookies de sessão, códigos de redefinição, chaves ou o corpo inteiro de uma requisição. O OWASP mantém [uma lista do que deixar de fora](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html). Uma exceção também pode levar um pedaço de dado na mensagem, então o acesso ao log também precisa ser limitado.

## Atividade guiada

1. Leia o ataque `error-with-details` em `stockgate/attacks.py`. Que três jeitos de causar um erro ele tenta? Quais a segunda aula fechou?
2. Um colega diz: "limite o nome do documento e a falha está corrigida". Explique por que essa não é a causa.
3. Preveja as duas saídas e depois execute no `python`:

```python
name = "ana\nERROR payment of order 3 refused"
print("ERROR wrong password for %s" % name)
print("ERROR wrong password for %r" % name)
```

4. Execute todos os testes e o verificador com `M02`. Depois compare a sua pasta `app` com `stockgate/0.2/app`.

Compare com a [resposta](../answers/README.pt-BR.md#erros-que-falam-demais).

## Resumo

O visitante recebe uma frase curta e uma referência. A equipe acha os detalhes no log, com a mesma referência. Um só lugar trata todo erro inesperado, e o log não tem segredo nem linha escrita por um visitante.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Expressões regulares lentas](../slow-regular-expressions/README.pt-BR.md)

# Limitar tentativas de senha

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Frear as tentativas sem deixar um atacante bloquear o dono da conta

## Pré-requisitos

[Erros que falam demais](../../m02/errors-that-say-too-much/README.pt-BR.md) e a sua pasta `my-stockgate`, com as correções do M02.

## Conceitos

O login do Stockgate aceita qualquer número de senhas erradas. Um atacante não digita ao acaso. Um programa envia primeiro as mais comuns e depois as que vazaram de outros sites. Um limite não melhora a senha, mas deixa a lista lenta demais para testar.

A pergunta difícil é o que contar:

| Contar por | O que impede | O que dá errado |
|---|---|---|
| Nome | Muitas tentativas contra uma pessoa | Qualquer um que envie cinco senhas erradas fecha a porta da Ana |
| Endereço | Uma máquina contra muitas pessoas | Um escritório inteiro pode usar o mesmo endereço |
| Nome e endereço juntos | Uma máquina contra uma pessoa | Muitos endereços, ou uma senha contra muitos nomes, ainda passam |

O Stockgate usa a terceira. Ela não impede tudo, e não dá ao atacante um botão para bloquear a dona da conta a partir de outro endereço.

Dois detalhes decidem se o limite funciona. Conte a tentativa antes de conferir a senha, para que requisições enviadas ao mesmo tempo também entrem na conta. E salve a contagem mesmo quando a resposta é um erro: o portal só salva uma requisição que dá certo, e um login recusado não dá.

## Exemplos

Primeiro a prova, em `tests/test_security.py`:

```python
def test_the_sixth_guess_waits(visitor):
    guess = {"name": "ana", "password": "wrong"}
    assert [visitor.post("/login", data=guess).status_code for _ in range(6)] == [401] * 5 + [429]
```

O limite precisa das horas. Crie `app/clock.py`, para que um teste possa mudar o tempo depois:

```python
"""The time in seconds. Tests change it instead of waiting."""
import time


def now() -> int:
    return int(time.time())
```

Acrescente esta tabela a `TABLES`, em `app/database.py`:

```sql
CREATE TABLE tries (name TEXT NOT NULL, address TEXT NOT NULL, at INTEGER NOT NULL);
```

Crie `app/limits.py`:

```python
"""Slow down whoever guesses. The count belongs to one name and one address together."""
import sqlite3

from fastapi import HTTPException, Request

from app import clock

TRIES = 5
WINDOW = 15 * 60


def count_try(db: sqlite3.Connection, request: Request, name: str) -> None:
    """Count this try before checking the password, and refuse it when there were too many."""
    address = request.client.host if request.client else ""
    db.execute("DELETE FROM tries WHERE at <= ?", (clock.now() - WINDOW,))
    db.execute("INSERT INTO tries (name, address, at) VALUES (?, ?, ?)", (name, address, clock.now()))
    total, first = db.execute("SELECT COUNT(*), MIN(at) FROM tries WHERE name = ? AND address = ?",
                              (name, address)).fetchone()
    if total > TRIES:
        db.rollback()
        wait = first + WINDOW - clock.now()
        raise HTTPException(429, "Too many tries. Wait and try again", {"Retry-After": str(wait)})
    # Saved now, because a refused login ends in an error and the request saves nothing else.
    db.commit()


def forget_tries(db: sqlite3.Connection, request: Request, name: str) -> None:
    address = request.client.host if request.client else ""
    db.execute("DELETE FROM tries WHERE name = ? AND address = ?", (name, address))
```

Em `app/access.py`, importe as duas funções e mude o começo de `login`. O resto da função continua igual:

```python
from app.limits import count_try, forget_tries


@router.post("/login")
def login(request: Request, db: Database, name: Annotated[str, Form(max_length=100)],
          password: Annotated[str, Form()]) -> Response:
    count_try(db, request, name)
    person = db.execute("SELECT * FROM people WHERE name = ? AND password = ?",
                        (name, hash_password(password))).fetchone()
    if person is None:
        raise HTTPException(401, "Wrong name or password")
    forget_tries(db, request, name)
```

Uma pergunta do M00 continua aberta: quem escolheu o endereço? Quando a conexão vem de `127.0.0.1`, o Uvicorn acredita no cabeçalho `X-Forwarded-For`, que um proxy usa para dizer quem é o visitante. Aqui não há proxy, então qualquer visitante pode escrevê-lo e parecer outra pessoa a cada tentativa. Desligue isso na última linha de `app/__main__.py`:

```python
uvicorn.run(create_app(), host="127.0.0.1", port=8000, proxy_headers=False)
```

Apague a pasta `data`, porque as tabelas mudaram, e confira:

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py unlimited-password-guesses
```

## Resultados esperados

Antes da correção, a sexta tentativa é tratada como a primeira:

```text
E       assert [401, 401, 401, 401, 401, 401] == [401, 401, 401, 401, 401, 429]
```

Depois dela, os testes passam e o verificador não acha problema. No portal em execução, a sexta senha errada recebe esta resposta, encurtada. O cabeçalho diz quantos segundos esperar:

```text
HTTP/1.1 429 Too Many Requests
retry-after: 900

{"detail":"Too many tries. Wait and try again"}
```

Também enviamos sete tentativas ao portal em execução, cada uma com um endereço local diferente em `X-Forwarded-For`. A primeira linha é sem `proxy_headers=False`, e a segunda é com ele:

```text
401 401 401 401 401 401 401
401 401 401 401 401 429 429
```

O verificador inicia o portal do jeito dele, então não vê essa linha. A etapa 0.3 tem um teste para ela. Os comandos deste módulo foram executados no Linux.

## Erros comuns

"no such table: tries" no terminal: você não apagou a pasta `data`. Contar só depois da resposta errada: muitas requisições ao mesmo tempo passam antes da primeira contagem. Contar em uma variável do programa: ao reiniciar, ela se perde, e duas cópias do programa contam separado. Atrás de um proxy de verdade, `proxy_headers=False` dá a todos os visitantes o endereço do proxy: nesse caso, confie no cabeçalho só quando ele vem do endereço desse proxy.

## Segurança

Seis tentativas bastam para provar que não há limite. Nunca faça isso com um login que não é seu: você pode bloquear pessoas reais, e o dono vê um ataque. A tabela guarda nomes e endereços, que são dados pessoais, por isso ela os apaga depois de 15 minutos.

## Atividade guiada

1. Preveja o que o teste mostra se você tirar a linha `db.commit()` de `count_try`. Depois experimente e devolva a linha.
2. Um colega prefere contar só pelo nome, com `address = ""` nas duas funções. O verificador aceita. Escreva o teste que pega o problema. Um atacante em outro endereço é `TestClient(portal, base_url="http://127.0.0.1", client=("127.0.0.2", 50000))`, com `from fastapi.testclient import TestClient` no topo.
3. Mais ou menos quantas tentativas por hora um endereço consegue fazer contra a Ana? E 100 endereços? O que o seu limite vê quando uma máquina testa uma senha contra 1000 nomes? Proponha mais uma medida e diga o que ela custa.

Compare com a [resposta](../answers/README.pt-BR.md#limitar-tentativas-de-senha).

## Resumo

Conte cada tentativa antes de conferi-la, por nome e endereço juntos, salve a contagem mesmo quando o login falha e diga quanto tempo esperar. O limite freia uma máquina contra uma pessoa. O resto fica para boas senhas e um segundo fator.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Próxima: Senhas que as pessoas conseguem usar](../passwords-people-can-use/README.pt-BR.md)

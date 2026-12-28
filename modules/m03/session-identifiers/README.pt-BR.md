# Identificadores de sessão

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Trocar uma sessão previsível por uma aleatória e renová-la no login

## Pré-requisitos

[Senhas que as pessoas conseguem usar](../passwords-people-can-use/README.pt-BR.md).

## Conceitos

Depois do login, o navegador não envia a senha de novo. Ele envia um cookie com o identificador de uma sessão, e o portal acredita que quem tem o identificador é a pessoa. Por algumas horas, esse valor vale tanto quanto a senha.

No Stockgate, os identificadores são 1, 2, 3, porque o SQLite numera as linhas. A Ana recebe o 2 e não precisa de ferramenta nenhuma para saber que o 1 existe. Um bom identificador tem três propriedades:

- **Ninguém consegue adivinhar.** `secrets.token_urlsafe(32)` pega 32 bytes aleatórios, 256 bits, do sistema operacional. Não há o que contar nem o que calcular.
- **O banco não o revela.** O portal guarda só o SHA-256 do identificador. Quem lê uma cópia do banco não consegue usar as sessões abertas.
- **O login o cria.** Cada login tem um valor novo, escolhido pelo servidor, e a sessão antiga daquele navegador termina.

A terceira impede a fixação de sessão. Alguns sistemas dão um identificador a todo visitante e o mantêm depois do login. Neles, um atacante planta um identificador conhecido no navegador da vítima, espera o login e usa o mesmo valor. O Stockgate nunca fez isso, e o novo teste garante que continue assim.

Por que um hash rápido é bom aqui e ruim para senhas? Uma senha vem de um mundo pequeno, o das palavras de que as pessoas gostam, e um hash rápido deixa o atacante testar esse mundo depressa. Ninguém consegue testar 256 bits aleatórios, em velocidade nenhuma. As senhas do portal ainda usam um hash rápido, e o M06 muda isso.

## Exemplos

A prova, em `tests/test_security.py`. Se você não tem o import de `TestClient` da primeira aula, acrescente no topo:

```python
from fastapi.testclient import TestClient


def with_cookie(portal, value):
    return TestClient(portal, base_url="http://127.0.0.1", client=("127.0.0.1", 50000),
                      cookies={"stockgate_session": value})


def test_a_session_cannot_be_guessed(portal, log_in):
    log_in("carla")
    assert with_cookie(portal, "1").get("/profile").status_code == 401
```

Em `app/database.py`, o identificador de `sessions` agora é um texto:

```sql
CREATE TABLE sessions (id TEXT PRIMARY KEY, person INTEGER NOT NULL REFERENCES people);
```

Junte tudo sobre sessões em um lugar só, `app/sessions.py`:

```python
"""Sessions: a random identifier for the browser, and only its hash in the database."""
import hashlib
import os
import secrets
import sqlite3

from fastapi import Request
from fastapi.responses import Response

from app import clock

COOKIE = "stockgate_session"


def hash_token(token: str) -> str:
    """A fast hash is enough here, because nobody can guess 256 random bits. Passwords are different."""
    return hashlib.sha256(token.encode()).hexdigest()


def start(db: sqlite3.Connection, request: Request, response: Response, person: int) -> None:
    """Every login has a new identifier, and the old one of this browser stops working."""
    end(db, request)
    token = secrets.token_urlsafe(32)
    db.execute("INSERT INTO sessions (id, person) VALUES (?, ?)", (hash_token(token), person))
    # PLANTED FLAW: cookie-readable-by-scripts
    response.set_cookie(COOKIE, token)


def find_person(db: sqlite3.Connection, request: Request) -> sqlite3.Row | None:
    """Return the person of the session of this browser."""
    person: sqlite3.Row | None = db.execute(
        "SELECT people.* FROM sessions JOIN people ON people.id = sessions.person WHERE sessions.id = ?",
        (hash_token(request.cookies.get(COOKIE, "")),)).fetchone()
    return person


def end(db: sqlite3.Connection, request: Request) -> None:
    """End the session of this browser on the server."""
    db.execute("DELETE FROM sessions WHERE id = ?", (hash_token(request.cookies.get(COOKIE, "")),))
```

As próximas aulas usam os imports `os` e `clock`. Em `app/access.py`, acrescente `from app import sessions`, apague a linha `COOKIE = "stockgate_session"`, escreva `sessions.COOKIE` no lugar de `COOKIE` em `logout` e substitua `current_person`:

```python
def current_person(request: Request, db: Database) -> sqlite3.Row:
    person = sessions.find_person(db, request)
    if person is None:
        raise HTTPException(401, "Log in first")
    return person
```

Em `login`, tudo depois de `forget_tries` vira:

```python
    response = go_to("/orders")
    sessions.start(db, request, response, person["id"])
    return response
```

Apague a pasta `data`, execute os testes e pergunte ao verificador sobre `predictable-session`.

## Resultados esperados

Antes da correção, um visitante que nunca fez login abre o perfil da Carla com o cookie `1`:

```text
E       AssertionError: assert 200 == 401
```

Depois dela, o verificador não acha problema. Este é um login no portal em execução: primeiro o cookie do navegador, depois a linha do banco. Os valores mudam a cada vez:

```text
set-cookie: stockgate_session=i73b-1GnLRA0ad8W7iDsA0YIdzGDvw_0a4EGWm13MRU; Path=/; SameSite=lax
('8fcd667ad71fb9e35b11c8083861252cc39a3e898e0f08f48af86c612e0850b1', 2)
```

O segundo valor não abre nada. O navegador teria que enviar um texto cujo hash fosse aquele.

## Erros comuns

Começar os números em 70000: a Ana continua subtraindo um. Usar o hash do nome, ou a hora do login: os dois podem ser calculados. Usar o módulo `random`: ele é feito para jogos e simulações, e o M06 mostra por quê. `NameError` com o nome `COOKIE`: um uso dele ficou em `access.py`.

## Segurança

O identificador é um segredo enquanto a sessão vive. Não o coloque em um endereço, em um log ou na captura de tela de um relatório. O que aparece acima é de uma sessão de prática que não existe mais.

## Atividade guiada

1. Para cada identificador, diga se um atacante consegue achar a sessão da Carla, e como: `carla-20261228`; o SHA-256 de `carla`; um número aleatório de 1 a 1000000; `secrets.token_urlsafe(32)`.
2. Escreva o teste `test_a_new_login_ends_the_old_session`: a Ana faz login duas vezes no mesmo navegador, recebe outro identificador, e o primeiro para de funcionar. O cookie está em `ana.cookies["stockgate_session"]`.
3. Tire a linha `end(db, request)` de `start` e execute o seu teste. Que parte falha? Devolva a linha.

Compare com a [resposta](../answers/README.pt-BR.md#identificadores-de-sessão).

## Resumo

Quem tem o identificador é a pessoa. Então tire-o de `secrets`, guarde só o hash dele e crie um novo a cada login. Um hash rápido serve para um valor aleatório longo, e nunca para uma senha.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Senhas que as pessoas conseguem usar](../passwords-people-can-use/README.pt-BR.md) · [Próxima: Proteger o cookie de sessão](../protecting-the-session-cookie/README.pt-BR.md)

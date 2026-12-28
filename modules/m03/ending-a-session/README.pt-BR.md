# Encerrar uma sessão

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Encerrar a sessão no servidor no logout, no vencimento e depois da troca de senha

## Pré-requisitos

[Proteger o cookie de sessão](../protecting-the-session-cookie/README.pt-BR.md).

## Conceitos

A Ana clica em "Log out" em um computador compartilhado. O portal manda o navegador apagar o cookie, e a página de login aparece. No servidor, nada mudou: a sessão continua sendo uma linha da tabela. Se alguém copiou o cookie antes, ele ainda abre o portal, e a Ana não tem nenhum botão para impedir isso.

Uma sessão termina quando o servidor a recusa. Isso deve acontecer em quatro casos:

- **A pessoa pede.** O logout apaga a linha deste navegador. "Log out everywhere" apaga todas as linhas da pessoa, para o caso de um celular perdido.
- **Ninguém a usa.** Depois de 30 minutos sem requisição, ela para de funcionar. Isso protege o computador que ficou aberto.
- **Ela está velha demais.** Depois de 8 horas ela termina, mesmo em uso. Sem esse limite, um ladrão que envia uma requisição de poucos em poucos minutos a mantém para sempre.
- **A senha mudou.** A pessoa talvez tenha trocado porque havia outra lá dentro. Trocar a fechadura e deixar o visitante na sala não ajuda.

Os tempos são uma escolha do negócio, não uma lei. Tempos menores protegem mais e irritam mais: um banco pode usar minutos, e um site de receitas pode usar semanas.

## Exemplos

Um teste não pode esperar 30 minutos. Ele troca `clock.now` por um relógio que anda quando você manda. Acrescente isto a `tests/test_security.py`, com os dois imports no topo:

```python
import pytest
from app import clock


@pytest.fixture
def moving(monkeypatch):
    class Clock:
        time = 1_800_000_000

    monkeypatch.setattr(clock, "now", lambda: Clock.time)
    return Clock


def test_logout_ends_a_copy_of_the_cookie(portal, log_in):
    ana = log_in("ana")
    copy = with_cookie(portal, ana.cookies["stockgate_session"])
    ana.post("/logout")
    assert copy.get("/orders").status_code == 401


def test_an_idle_session_ends(log_in, moving):
    ana = log_in("ana")
    moving.time += 30 * 60
    assert ana.get("/orders").status_code == 401
```

Em `app/database.py`, a sessão agora lembra quando começou e quando foi vista pela última vez:

```sql
CREATE TABLE sessions (id TEXT PRIMARY KEY, person INTEGER NOT NULL REFERENCES people,
                       started INTEGER NOT NULL, seen INTEGER NOT NULL);
```

Em `app/sessions.py`, acrescente os dois limites abaixo de `COOKIE`, substitua `find_person` e acrescente `end_all`:

```python
IDLE = 30 * 60
LONGEST = 8 * 60 * 60


def find_person(db: sqlite3.Connection, request: Request) -> sqlite3.Row | None:
    """Return the person of a session that is still valid."""
    now = clock.now()
    session = hash_token(request.cookies.get(COOKIE, ""))
    person: sqlite3.Row | None = db.execute(
        "SELECT people.* FROM sessions JOIN people ON people.id = sessions.person"
        " WHERE sessions.id = ? AND sessions.seen > ? AND sessions.started > ?",
        (session, now - IDLE, now - LONGEST)).fetchone()
    if person is not None:
        db.execute("UPDATE sessions SET seen = ? WHERE id = ?", (now, session))
    return person


def end_all(db: sqlite3.Connection, person: int) -> None:
    db.execute("DELETE FROM sessions WHERE person = ?", (person,))
```

Em `start`, o `INSERT` preenche as duas colunas novas:

```python
    db.execute("INSERT INTO sessions (id, person, started, seen) VALUES (?, ?, ?, ?)",
               (hash_token(token), person, clock.now(), clock.now()))
```

Em `app/access.py`, substitua `logout` e acrescente a versão maior dele:

```python
@router.post("/logout")
def logout(request: Request, db: Database) -> Response:
    sessions.end(db, request)
    response = go_to("/login")
    response.delete_cookie(sessions.COOKIE)
    return response


@router.post("/logout/everywhere")
def logout_everywhere(db: Database, person: Person) -> Response:
    sessions.end_all(db, person["id"])
    response = go_to("/login")
    response.delete_cookie(sessions.COOKIE)
    return response
```

Em `reset`, coloque esta linha logo antes do último `return`:

```python
    sessions.end_all(db, person["id"])
```

Em `app/templates/base.html`, acrescente o botão abaixo do botão de logout:

```html
    <form method="post" action="/logout/everywhere"><button>Log out everywhere</button></form>
```

Apague a pasta `data`, execute os testes e pergunte ao verificador sobre `session-survives-the-logout`.

## Resultados esperados

Antes da correção, os dois testes falham pelo mesmo motivo, uma sessão que o servidor ainda aceita:

```text
FAILED tests/test_security.py::test_logout_ends_a_copy_of_the_cookie - Assert...
FAILED tests/test_security.py::test_an_idle_session_ends - AssertionError: as...
```

Depois dela, eles passam, e o verificador não acha problema. O teste de 30 minutos leva uma fração de segundo.

## Erros comuns

Esvaziar o cookie de outro jeito, como `max_age=0`: continua sendo uma ordem ao navegador, e a cópia está em outro lugar. Escrever o prazo no cookie: quem o controla é o visitante. Renovar `started` a cada requisição: as 8 horas nunca chegam. Esquecer as linhas antigas: uma sessão vencida não funciona, mas a linha dela fica na tabela. Um serviço de verdade as apaga de tempos em tempos.

## Segurança

Quando copiar um cookie para testar o logout, use a sua própria sessão de prática. Em um incidente real, "sair de todos os lugares" é uma das primeiras ações: tira o atacante de lá enquanto você procura a causa.

## Atividade guiada

1. Escreva um teste para o limite total: a Ana abre `/orders` a cada 20 minutos durante 8 horas. Antes de executar, escreva a lista de respostas que você espera.
2. Escreva um teste para "Log out everywhere": a Ana tem duas sessões, e o Bruno tem uma. Quem precisa fazer login de novo?
3. Preveja: a Ana abre só `/orders/999`, que responde 404, a cada 10 minutos. O que ela recebe na terceira vez? Olhe a função `database`, em `app/database.py`, antes de responder.

Compare com a [resposta](../answers/README.pt-BR.md#encerrar-uma-sessão).

## Resumo

O cookie é uma cópia da chave, e a fechadura está no servidor. Encerre a sessão lá: no logout, depois de um tempo sem uso, depois de um tempo total e quando a senha muda. Teste o tempo com um relógio que você move.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Proteger o cookie de sessão](../protecting-the-session-cookie/README.pt-BR.md) · [Próxima: Recuperação de senha segura](../safe-password-reset/README.pt-BR.md)

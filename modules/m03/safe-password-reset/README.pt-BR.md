# Recuperação de senha segura

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Montar uma recuperação com código aleatório que vence, vale uma vez e não revela nada

## Pré-requisitos

[Encerrar uma sessão](../ending-a-session/README.pt-BR.md).

## Conceitos

"Esqueci a minha senha" é um segundo login. Quem tem o código entra sem a senha, então o código merece o mesmo cuidado. No Stockgate, os códigos também são 1, 2, 3. A Ana pede um código para si e recebe o 1. Depois pede um em nome da Carla e sabe, sem ver, que é o 2.

Um código aleatório fecha essa porta, e uma boa recuperação tem mais regras. Cada uma responde a uma pergunta:

| E se | Regra |
|---|---|
| Alguém tentar adivinhar o código? | 256 bits aleatórios, como na sessão |
| Alguém ler uma cópia do banco? | Só o hash é guardado |
| Alguém achar uma mensagem antiga? | Ele vale por 15 minutos e uma vez, e um código novo cancela o anterior |
| Alguém quiser saber quem tem conta? | A resposta é igual para qualquer nome |
| Alguém encher a caixa de mensagens da Ana? | Um limite de solicitações por nome e endereço |
| Não foi a Ana quem trocou? | Uma mensagem avisa, e todas as sessões terminam |

A recuperação também não faz login sozinha. A pessoa vai para a página de login e passa por todas as conferências dela, inclusive o segundo fator da próxima aula.

## Exemplos

A prova, em `tests/test_security.py`. As duas primeiras funções são auxiliares:

```python
def ask_for_a_code(visitor, ana):
    visitor.post("/forgot", data={"name": "ana"})
    return ana.get("/mail").text.split("Your reset code is ")[-1].split("<")[0]


def change(visitor, code, password="blue pallets sing"):
    return visitor.post("/reset", data={"code": code, "password": password}).status_code


def test_the_code_of_carla_cannot_be_guessed(visitor, log_in):
    own = ask_for_a_code(visitor, log_in("ana"))
    visitor.post("/forgot", data={"name": "carla"})
    following = str(int(own) + 1) if own.isdigit() else "2"
    assert change(visitor, following) == 400


def test_the_code_expires(visitor, log_in, moving):
    code = ask_for_a_code(visitor, log_in("ana"))
    moving.time += 15 * 60
    assert change(visitor, code) == 400
```

Em `app/database.py`, a tabela muda:

```sql
CREATE TABLE reset_codes (code TEXT PRIMARY KEY, person INTEGER NOT NULL REFERENCES people,
                          expires INTEGER NOT NULL);
```

Em `app/access.py`, mude os imports e substitua as duas funções:

```python
import secrets
from app import clock, sessions

RESET_LASTS = 15 * 60


@router.post("/forgot")
def forgot(request: Request, db: Database, name: Annotated[str, Form(max_length=100)]) -> Response:
    # Without a limit, anyone could fill the mailbox of another person.
    count_try(db, request, "reset of " + name)
    person = db.execute("SELECT * FROM people WHERE name = ?", (name,)).fetchone()
    if person is not None:
        code = secrets.token_urlsafe(32)
        db.execute("DELETE FROM reset_codes WHERE person = ?", (person["id"],))
        db.execute("INSERT INTO reset_codes (code, person, expires) VALUES (?, ?, ?)",
                   (sessions.hash_token(code), person["id"], clock.now() + RESET_LASTS))
        db.execute("INSERT INTO mail (person, text) VALUES (?, ?)", (person["id"], f"Your reset code is {code}"))
    # The answer is the same for a name that does not exist.
    return go_to("/reset")


@router.post("/reset")
def reset(db: Database, code: Annotated[str, Form(max_length=100)], password: Annotated[str, Form()]) -> Response:
    # Deleting and reading in one command: two requests at the same time cannot use the same code.
    found = db.execute("DELETE FROM reset_codes WHERE code = ? AND expires > ? RETURNING person",
                       (sessions.hash_token(code), clock.now())).fetchone()
    if found is None:
        raise HTTPException(400, "Unknown or expired code")
    person = db.execute("SELECT * FROM people WHERE id = ?", (found["person"],)).fetchone()
    problem = problem_with(password, person["name"])
    if problem is not None:
        # An error saves nothing, so the code still works for another password.
        raise HTTPException(422, problem)
    db.execute("UPDATE people SET password = ? WHERE id = ?", (hash_password(password), person["id"]))
    db.execute("INSERT INTO mail (person, text) VALUES (?, ?)", (person["id"], "Your password was changed"))
    # Whoever was inside with the old password goes out.
    sessions.end_all(db, person["id"])
    return go_to("/login")
```

Apague a pasta `data`, execute os testes e pergunte ao verificador sobre `predictable-reset-code`.

## Resultados esperados

Antes da correção, o código `2` troca a senha da Carla, e um código nunca envelhece:

```text
E       AssertionError: assert 200 == 400
E        +  where 200 = change(<starlette.testclient.TestClient object at 0x7f6921a3cc80>, '2')
```

Depois dela, os dois testes passam, e o verificador mostra:

```text
1 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

Repare no 422 de uma senha fraca. O código já foi apagado pelo primeiro comando, mas o erro desfaz a requisição inteira, então a pessoa pode tentar de novo com o mesmo código. A transação que jogava fora a contagem de tentativas na primeira aula ajuda você aqui.

## Erros comuns

"Este nome não existe": ajuda a Ana, e também quem monta uma lista de contas. As mesmas palavras em um tempo diferente: se só um nome real espera o envio de um e-mail, a demora dá a resposta. Envie depois, fora da requisição. Ler o código primeiro e apagar depois: duas requisições no mesmo instante podem lê-lo, as duas. Perguntas de segurança, como o nome do animal de estimação: outras pessoas sabem as respostas.

## Segurança

A caixa de mensagens do Stockgate é uma página do portal, então nada é enviado a ninguém. Nunca teste a recuperação de um serviço real com o nome de outra pessoa: ela recebe uma mensagem que parece um ataque, porque é um.

## Atividade guiada

1. Escreva três testes: o código funciona uma vez, uma senha fraca não o gasta, e `ana` e `nobody` recebem as mesmas respostas em seis requisições a `/forgot`.
2. Revise este projeto de outra equipe. Ache pelo menos cinco problemas e diga o que alguém poderia fazer com cada um:

```text
1. The person types the email. If it is unknown, the page says "We do not know this email".
2. The service sends a code of 6 digits, valid for 24 hours. The form accepts any number of tries.
3. The log has the line "reset code 482913 sent to ana@example.com".
4. With the right code, the person chooses a password and is logged in at once.
5. The other sessions stay open, so that nobody loses work.
```

3. O seu formulário `/reset` não tem limite de tentativas, de propósito. Por que isso é aceitável aqui, e não no projeto acima?

Compare com a [resposta](../answers/README.pt-BR.md#recuperação-de-senha-segura).

## Resumo

Trate a recuperação como um login. O código é aleatório, guardado como hash, vale por pouco tempo e uma vez só. A resposta não diz nada sobre quem existe. No fim, as sessões se fecham, a pessoa é avisada, e o login faz o seu trabalho normal.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Encerrar uma sessão](../ending-a-session/README.pt-BR.md) · [Próxima: Um segundo fator](../a-second-factor/README.pt-BR.md)

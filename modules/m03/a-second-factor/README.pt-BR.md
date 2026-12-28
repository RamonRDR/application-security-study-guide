# Um segundo fator

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Acrescentar códigos temporários ao login e explicar que ataques ainda passam

## Pré-requisitos

[Recuperação de senha segura](../safe-password-reset/README.pt-BR.md).

## Conceitos

A Ana usou a mesma senha em outro site, e esse site vazou. Agora alguém a digita no Stockgate e acerta na primeira tentativa. O limite de tentativas vê um login, e ele está certo. Uma senha prova só que alguém a conhece.

Um segundo fator pede algo de outro tipo: aqui, algo que a Ana tem. O celular dela e o portal compartilham um segredo. A cada 30 segundos, os dois calculam os mesmos seis dígitos a partir do segredo e da hora. Isso é o TOTP, da [RFC 6238](https://datatracker.ietf.org/doc/html/rfc6238), e nenhuma mensagem viaja entre eles.

Quatro decisões fazem isso funcionar:

- **Relógios diferem.** O portal aceita o passo atual e os dois vizinhos.
- **Cada passo vale uma vez.** Quem vê o código por cima do ombro da Ana não consegue usá-lo depois dela. O padrão exige isso.
- **Seis dígitos precisam de limite.** As cinco tentativas da primeira aula contam aqui também.
- **Um formulário, uma resposta.** Se o portal dissesse "agora o código", confirmaria ao atacante que a senha está certa.

Alguns ataques ainda passam. Uma página falsa pode pedir à Ana a senha e o código e usar os dois naquele momento. O código não sabe que página o pediu. Uma sessão roubada não precisa de login nenhum. As passkeys resistem à página falsa: o navegador liga cada chave ao endereço do site verdadeiro e não a oferece a outro. O NIST chama isso de resistência a phishing e diz que códigos digitados [não a têm](https://pages.nist.gov/800-63-4/sp800-63b/authenticators).

## Exemplos

Crie `app/codes.py`:

```python
"""Codes that change every 30 seconds, as in RFC 6238. The phone and the portal know the same secret."""
import base64
import hashlib
import hmac
import secrets
import sqlite3

from app import clock

STEP = 30


def new_secret() -> str:
    return base64.b32encode(secrets.token_bytes(20)).decode()


def code_at(secret: str, step: int) -> str:
    """The six digits of one step of 30 seconds."""
    # The standard and the applications of the phones use SHA-1 here. Its known weakness does not affect HMAC.
    digest = hmac.digest(base64.b32decode(secret), step.to_bytes(8), hashlib.sha1)
    start = digest[-1] & 15
    return f"{(int.from_bytes(digest[start:start + 4]) & 0x7FFFFFFF) % 1_000_000:06}"


def use_code(db: sqlite3.Connection, person: int, secret: str, code: str) -> bool:
    """Accept the current step and its two neighbors, because clocks differ. Each step works only once."""
    current = clock.now() // STEP
    for step in (current - 1, current, current + 1):
        if hmac.compare_digest(code_at(secret, step).encode(), code.encode()):
            changed = db.execute("UPDATE people SET last_step = ? WHERE id = ? AND last_step < ?", (step, person, step))
            return changed.rowcount == 1
    return False
```

Em `app/access.py`, importe `use_code` e mude o começo de `login`, até a linha do `raise`:

```python
from app.codes import use_code


@router.post("/login")
def login(request: Request, db: Database, name: Annotated[str, Form(max_length=100)],
          password: Annotated[str, Form()], code: Annotated[str, Form(max_length=10)] = "") -> Response:
    count_try(db, request, name)
    person = db.execute("SELECT * FROM people WHERE name = ? AND password = ?",
                        (name, hash_password(password))).fetchone()
    # One answer for every mistake, so that nobody learns which part was right.
    if person is None or (person["second_factor"] and not use_code(db, person["id"], person["second_factor"], code)):
        raise HTTPException(401, "Wrong name, password or code")
```

As páginas que o ligam e desligam estão prontas na etapa 0.3. Leia e copie:

```bash
cp ../application-security-study-guide/stockgate/0.3/app/second_factor.py app/
cp ../application-security-study-guide/stockgate/0.3/app/templates/second_factor.html app/templates/
cp ../application-security-study-guide/stockgate/0.3/app/templates/login.html app/templates/
cp ../application-security-study-guide/stockgate/0.3/app/templates/base.html app/templates/
```

Em `app/database.py`, a tabela `people` ganha três colunas, e `prepare` diz os nomes das que preenche:

```sql
CREATE TABLE people (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, company TEXT NOT NULL,
                     role TEXT NOT NULL, phone TEXT NOT NULL, greeting TEXT NOT NULL, password TEXT NOT NULL,
                     second_factor TEXT, new_second_factor TEXT, last_step INTEGER NOT NULL DEFAULT 0);
```

```python
        connection.executemany("INSERT INTO people (id, name, company, role, phone, greeting, password)"
                               " VALUES (?, ?, ?, ?, ?, ?, ?)", people)
```

Em `app/main.py`, importe `second_factor` junto com os outros módulos de `app` e acrescente-o à lista de routers:

```python
    for module in (access, second_factor, people, orders, partners):
```

Apague a pasta `data`, inicie o portal, abra "Second factor" como Ana e clique em "Start". Você pode digitar o segredo em um aplicativo de códigos. Sem celular, este comando, em outro terminal, faz o trabalho dele, com o seu segredo no lugar de `SECRET`:

```bash
python -c "import time; from app.codes import code_at; print(code_at('SECRET', int(time.time()) // 30))"
```

## Resultados esperados

Depois de ligar, enviamos cinco logins como Ana ao portal em execução: a senha certa com o código que tinha acabado de ligar o fator, sem código, uma senha errada e, 31 segundos depois, a senha certa com um código novo, duas vezes. Este é o status de cada um:

```text
401 401 401 303 401
```

As quatro recusas têm o mesmo texto, `Wrong name, password or code`. A primeira e a última são códigos já usados. Agora o módulo inteiro:

```bash
python ../application-security-study-guide/practice/check.py M03
```

```text
5 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

## Erros comuns

Ligar antes de a pessoa provar que o celular tem o segredo: um erro e a conta fica fechada. Deixar uma sessão desligá-lo sem código: um cookie roubado tira a proteção. Aceitar muitos passos "para ajudar": cada um dá mais uma chance a um palpite. Um código que nunca funciona: confira o relógio da máquina.

## Segurança

O portal precisa ler o segredo para calcular, então não pode guardar só um hash. Uma cópia do banco o revela, e esse é um motivo para proteger o arquivo. O comando acima deixa o segredo no histórico do terminal: use só um da prática.

## Atividade guiada

1. Diga se cada ataque ainda passa, e por quê: (a) a senha vazou de outro site; (b) alguém lê o código por cima do ombro da Ana e o usa 10 segundos depois do login dela; (c) uma página falsa pede a senha e o código e os usa na hora; (d) alguém copia o cookie de sessão de um computador aberto; (e) alguém toma a caixa de mensagens da Ana e usa a recuperação.
2. A Ana perde o celular. O que ela pode fazer neste portal? Proponha dois jeitos de recuperação e diga como um atacante tentaria usar cada um.
3. Compare o seu trabalho com a etapa: copie `tests/test_identity.py` de `stockgate/0.3/tests` para a sua pasta `tests` e execute todos os testes. Um falha. Qual, e ele mostra uma falha do seu portal?

Compare com a [resposta](../answers/README.pt-BR.md#um-segundo-fator).

## Resumo

Um segundo fator barra quem tem só a senha. Dê a cada código um único uso, vida curta e um limite, e uma só resposta para todos os erros. Ele não barra uma página falsa que age na hora, nem uma sessão roubada. As passkeys barram a primeira, e o cuidado com as sessões limita a segunda.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Recuperação de senha segura](../safe-password-reset/README.pt-BR.md) · [Próxima: Erros comuns com JWT](../mistakes-with-jwt/README.pt-BR.md)

# Atualizar senhas guardadas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Levar as senhas guardadas para um hash lento sem pedir uma nova a todos

## Pré-requisitos

[Hash, assinatura ou cifra](../choosing-the-right-tool/README.pt-BR.md). **Não** apague a pasta `data` nesta aula. Se você não tem uma, inicie o portal uma vez e pare.

## Conceitos

Alguém copiou o banco. As senhas estão em SHA-256, então ninguém as lê diretamente. O atacante calcula o SHA-256 de cada senha comum e procura na tabela. O limite de tentativas não ajuda, porque tudo isso acontece longe do portal.

O SHA-256 tem dois problemas aqui. Ele é rápido, e a velocidade serve ao atacante. E senhas iguais têm hashes iguais, então um cálculo testa todo mundo de uma vez. As respostas são:

- **Um hash lento.** O scrypt gasta tempo e memória de propósito. Usamos 16 MB de memória e 5 voltas, uma das configurações da [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html). A OWASP prefere o Argon2id, que precisa de um pacote. O scrypt vem com o Python.
- **Um sal.** Bytes aleatórios, diferentes para cada pessoa, entram no cálculo. Eles são guardados com o hash e não são segredo. Cada tentativa agora testa uma pessoa.

Como levar as senhas antigas, se ninguém as conhece? Esperar cada login deixa sem proteção a pessoa que nunca volta. Então fazemos em duas etapas. Hoje, calculamos o scrypt do SHA-256 antigo, para todos. No próximo login de cada pessoa, o portal conhece a senha por um instante e guarda a forma direta.

## Exemplos

Primeiro, meça na sua máquina:

```bash
python -m timeit -s "import hashlib" "hashlib.sha256(b'guess').digest()"
python -m timeit -s "import hashlib" "hashlib.scrypt(b'guess', salt=b'0123456789abcdef', n=2**14, r=8, p=5)"
```

A prova, em `tests/test_security.py`. O segundo teste monta os dados de ontem:

```python
import hashlib
from contextlib import closing
from app.database import connect, prepare


def stored(portal, name):
    with closing(connect(portal.state.folder)) as db:
        return db.execute("SELECT password FROM people WHERE name = ?", (name,)).fetchone()[0]


def test_a_stored_password_is_slow_to_try(portal):
    assert stored(portal, "ana").startswith("scrypt$")


def test_an_old_password_is_protected_before_the_login(portal, visitor):
    old = hashlib.sha256(b"ana-practice").hexdigest()
    with closing(connect(portal.state.folder)) as db, db:
        db.execute("UPDATE people SET password = ?", (old,))
        db.execute("PRAGMA user_version = 3")
    prepare(portal.state.folder)
    assert stored(portal, "ana").startswith("scrypt-of-sha256$") and old not in stored(portal, "ana")
    assert visitor.post("/login", data={"name": "ana", "password": "ana-practice"}).status_code == 200
    assert stored(portal, "ana").startswith("scrypt$")
```

Acrescente isto ao fim de `app/passwords.py`, com os três imports no início:

```python
import hashlib
import hmac
import secrets

# 2**COST rounds of 8 blocks, 5 times: 16 MB of memory and some tenths of a second for each try.
COST, BLOCKS, TIMES = 14, 8, 5


def scrypt(text: str, salt: str, cost: int, blocks: int, times: int) -> str:
    return hashlib.scrypt(text.encode(), salt=bytes.fromhex(salt), n=2**cost, r=blocks, p=times,
                          maxmem=256 * blocks * 2**cost, dklen=32).hex()


def hash_password(password: str, kind: str = "scrypt") -> str:
    """The numbers stay with the hash, so that they can grow later without losing the old ones."""
    salt = secrets.token_hex(16)
    return f"{kind}${COST}${BLOCKS}${TIMES}${salt}${scrypt(password, salt, COST, BLOCKS, TIMES)}"


def wrap_old_hash(old: str) -> str:
    """Protect a SHA-256 of an earlier stage today, without knowing the password."""
    return hash_password(old, "scrypt-of-sha256")


def check_password(password: str, stored: str | None) -> bool:
    """Without a stored password the work is the same, so the time does not tell which names exist."""
    kind, cost, blocks, times, salt, expected = (stored or NOBODY).split("$")
    text = hashlib.sha256(password.encode()).hexdigest() if kind == "scrypt-of-sha256" else password
    same = hmac.compare_digest(scrypt(text, salt, int(cost), int(blocks), int(times)), expected)
    return same and stored is not None


def is_old(stored: str) -> bool:
    return not stored.startswith(f"scrypt${COST}${BLOCKS}${TIMES}$")


# Nobody has this password.
NOBODY = hash_password(secrets.token_hex(16))
```

Em `app/database.py`, apague a antiga `hash_password` e o import de `hashlib`. Se houver uma linha `FORMAT = 3`, apague também. Acrescente a função `upgrade` e substitua `prepare`:

```python
from app.passwords import hash_password, wrap_old_hash

# The number of the tables and of what they keep. SQLite stores it in the file as user_version.
FORMAT = 4


def upgrade(connection: sqlite3.Connection) -> None:
    """Bring the data of an earlier stage to this one in one transaction: all of it, or nothing."""
    with connection:
        # Nobody else writes from here on, so two portals that start together do not do it twice.
        connection.execute("BEGIN IMMEDIATE")
        version = connection.execute("PRAGMA user_version").fetchone()[0]
        # Nobody wrote the number in some folders, and SQLite answers 0. Their tables say if they are of format 3.
        if version == 0 and "last_step" in [column["name"] for column in connection.execute("PRAGMA table_info(people)")]:
            version = 3
        if version == 3:
            for person in connection.execute("SELECT id, password FROM people").fetchall():
                connection.execute("UPDATE people SET password = ? WHERE id = ?",
                                   (wrap_old_hash(person["password"]), person["id"]))
            version = 4
        if version != FORMAT:
            raise RuntimeError("This folder has the data of another stage. Delete it and start again")
        connection.execute(f"PRAGMA user_version = {FORMAT}")


def prepare(folder: Path) -> None:
    """Create the tables and the fictional data the first time, and upgrade them when they are old."""
    exists = (folder / "stockgate.db").exists()
    connection = connect(folder)
    try:
        if exists:
            upgrade(connection)
            return
        connection.executescript(TABLES + f"PRAGMA user_version = {FORMAT};")
        people = [(*person[:-1], hash_password(person[-1])) for person in PEOPLE]
        connection.executemany("INSERT INTO people (id, name, company, role, phone, greeting, password)"
                               " VALUES (?, ?, ?, ?, ?, ?, ?)", people)
        connection.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", ORDERS)
        connection.commit()
    finally:
        connection.close()
```

Em `app/access.py`, `hash_password` agora vem de `app.passwords`. Mude os imports e substitua `login`:

```python
from app.database import Database
from app.passwords import check_password, hash_password, is_old, problem_with


@router.post("/login")
def login(request: Request, db: Database, name: Annotated[str, Form(max_length=100)],
          password: Annotated[str, Form(max_length=1000)], code: Annotated[str, Form(max_length=10)] = "") -> Response:
    count_try(db, request, name)
    person = db.execute("SELECT * FROM people WHERE name = ?", (name,)).fetchone()
    right = check_password(password, person["password"] if person else None)
    # One answer for every mistake, so that nobody learns which part was right.
    if not right or person is None or (
            person["second_factor"] and not use_code(db, person["id"], person["second_factor"], code)):
        raise HTTPException(401, "Wrong name, password or code")
    forget_tries(db, request, name)
    if is_old(person["password"]):
        # Only now the portal knows the password, so this is the moment to store it in the new way.
        db.execute("UPDATE people SET password = ? WHERE id = ?", (hash_password(password), person["id"]))
    response = go_to("/orders")
    sessions.start(db, request, response, person["id"])
    return response
```

Em `reset`, mude também o campo para `password: Annotated[str, Form(max_length=1000)]`. Os testes fazem login muitas vezes, então usam menos trabalho com o mesmo algoritmo. Em `tests/conftest.py`, importe `passwords` com `from app import passwords` e acrescente estas linhas à fixture `portal`, antes de `return create_app()`:

```python
    monkeypatch.setattr(passwords, "COST", 4)
    monkeypatch.setattr(passwords, "NOBODY", passwords.hash_password("nobody"))
```

Execute os testes e pergunte ao verificador sobre `fast-password-hash`. Depois, veja os seus dados antigos de verdade, inicie o portal, faça login como Ana e veja de novo, em outro terminal:

```bash
python -c "import sqlite3; [print(*row) for row in sqlite3.connect('data/stockgate.db').execute('SELECT name, substr(password, 1, 36) FROM people')]"
```

## Resultados esperados

Na nossa máquina, uma tentativa com SHA-256 levou menos de um milionésimo de segundo, e uma com scrypt levou 159 milissegundos:

```text
1000000 loops, best of 5: 338 nsec per loop
2 loops, best of 5: 159 msec per loop
```

Antes da correção, o primeiro teste falha porque a senha é um SHA-256 simples. Depois dela, todos passam. Esta é a tabela antes da mudança, depois do início do portal e depois do login da Ana, encurtada pelo comando:

```text
carla 33975dca8b9a4e367f858b6821363b447a81
ana ee2d98b65f8d2caa436b1ef151b4fa834c2e
bruno 5d418b3f04393612e07920f51ecc48baa52d

carla scrypt-of-sha256$14$8$5$5d413de2eefe
ana scrypt-of-sha256$14$8$5$76d3943f142d
bruno scrypt-of-sha256$14$8$5$ea69ae06b0eb

carla scrypt-of-sha256$14$8$5$5d413de2eefe
ana scrypt$14$8$5$010874447e56bf011f6d41
bruno scrypt-of-sha256$14$8$5$ea69ae06b0eb
```

Ninguém perdeu a senha, e o Bruno, que não voltou, também está protegido. Também enviamos logins errados ao portal em execução. Um nome que existe levou 167 ms e um que não existe levou 168 ms, a mediana de 5 de cada.

## Erros comuns

Só acrescentar um sal ao SHA-256: ele continua rápido. O sal fica guardado ao lado do hash, então quem copia a tabela também o tem, e o ataque do verificador também o usa. Procurar com `WHERE password = ?`: com um sal, cada cálculo dá outro texto, então leia a linha e compare. "ImportError" com o nome `hash_password`: algum arquivo ainda importa de `app.database`. Aumentar o custo sem medir: cada login também o usa, e muitos ao mesmo tempo podem ocupar o servidor.

## Segurança

Em um serviço real, copie o banco antes de uma mudança como esta e tente primeiro na cópia. Essa cópia ainda tem os hashes rápidos. Guarde-a fechada e apague quando a versão nova estiver confirmada. Os backups mais antigos também os têm.

## Atividade guiada

1. Um atacante tem a tabela de 1000 pessoas e uma lista de 10 milhões de senhas. Com as suas duas medidas, e um processador, calcule o tempo para tentar a lista inteira contra todos, antes e depois. Depois calcule o tempo para tentar só as 1000 mais comuns contra a Ana. O que o último número diz?
2. Um colega chama `connection.commit()` depois de cada pessoa dentro de `upgrade`, "para economizar memória". A máquina para no meio. Preveja o que acontece no próximo início, e com quem.
3. No ano que vem, as máquinas são mais rápidas. Escreva um teste que aumenta `COST` para 5, faz login como Ana e mostra que só a senha dela mudou.

Compare com a [resposta](../answers/README.pt-BR.md#atualizar-senhas-guardadas).

## Resumo

Guarde senhas com um hash lento, um sal para cada pessoa e os números do cálculo. Envolva os hashes antigos hoje, em uma transação, e guarde a forma direta no próximo login. Hashes lentos ganham tempo. Eles não salvam uma senha que todos tentam primeiro.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Hash, assinatura ou cifra](../choosing-the-right-tool/README.pt-BR.md) · [Próxima: Números que ninguém adivinha](../numbers-nobody-can-guess/README.pt-BR.md)

# Actualizar contraseñas guardadas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Llevar las contraseñas guardadas a un hash lento sin pedir una nueva a todos

## Prerrequisitos

[Hash, firma o cifrado](../choosing-the-right-tool/README.es.md). **No** borres la carpeta `data` en esta lección. Si no tienes una, inicia el portal una vez y detenlo.

## Conceptos

Alguien copió la base de datos. Las contraseñas están en SHA-256, así que nadie las lee directamente. El atacante calcula el SHA-256 de cada contraseña común y lo busca en la tabla. El límite de intentos no ayuda, porque todo esto ocurre lejos del portal.

SHA-256 tiene dos problemas aquí. Es rápido, y la velocidad le sirve al atacante. Y contraseñas iguales tienen hashes iguales, así que un cálculo prueba a todos a la vez. Las respuestas son:

- **Un hash lento.** scrypt gasta tiempo y memoria a propósito. Usamos 16 MB de memoria y 5 vueltas, una de las configuraciones de la [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html). OWASP prefiere Argon2id, que necesita un paquete. scrypt viene con Python.
- **Una sal.** Bytes aleatorios, distintos para cada persona, entran en el cálculo. Se guardan con el hash y no son un secreto. Cada intento prueba ahora a una sola persona.

¿Cómo llevar las contraseñas viejas, si nadie las conoce? Esperar cada inicio de sesión deja sin protección a la persona que nunca vuelve. Así que lo hacemos en dos etapas. Hoy calculamos el scrypt del SHA-256 viejo, para todos. En el próximo inicio de sesión de cada persona, el portal conoce la contraseña por un instante y guarda la forma directa.

## Ejemplos

Primero, mide en tu equipo:

```bash
python -m timeit -s "import hashlib" "hashlib.sha256(b'guess').digest()"
python -m timeit -s "import hashlib" "hashlib.scrypt(b'guess', salt=b'0123456789abcdef', n=2**14, r=8, p=5)"
```

La demostración, en `tests/test_security.py`. La segunda prueba arma los datos de ayer:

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

Agrega esto al final de `app/passwords.py`, con los tres imports al inicio:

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

En `app/database.py`, borra la antigua `hash_password` y el import de `hashlib`. Si hay una línea `FORMAT = 3`, bórrala también. Agrega la función `upgrade` y reemplaza `prepare`:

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

En `app/access.py`, `hash_password` ahora viene de `app.passwords`. Cambia los imports y reemplaza `login`:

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

En `reset`, cambia también el campo a `password: Annotated[str, Form(max_length=1000)]`. Las pruebas inician sesión muchas veces, así que usan menos trabajo con el mismo algoritmo. En `tests/conftest.py`, importa `passwords` con `from app import passwords` y agrega estas líneas a la fixture `portal`, antes de `return create_app()`:

```python
    monkeypatch.setattr(passwords, "COST", 4)
    monkeypatch.setattr(passwords, "NOBODY", passwords.hash_password("nobody"))
```

Ejecuta las pruebas y pregunta al verificador por `fast-password-hash`. Después, mira tus datos viejos de verdad, inicia el portal, inicia sesión como Ana y mira otra vez, en otra terminal:

```bash
python -c "import sqlite3; [print(*row) for row in sqlite3.connect('data/stockgate.db').execute('SELECT name, substr(password, 1, 36) FROM people')]"
```

## Resultados esperados

En nuestro equipo, un intento con SHA-256 tardó menos de una millonésima de segundo, y uno con scrypt tardó 159 milisegundos:

```text
1000000 loops, best of 5: 338 nsec per loop
2 loops, best of 5: 159 msec per loop
```

Antes de la corrección, la primera prueba falla porque la contraseña es un SHA-256 simple. Después de ella, todas pasan. Esta es la tabla antes del cambio, después del inicio del portal y después de que Ana inició sesión, acortada por el comando:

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

Nadie perdió su contraseña, y Bruno, que no volvió, también está protegido. También enviamos inicios de sesión incorrectos al portal en ejecución. Un nombre que existe tardó 167 ms y uno que no existe tardó 168 ms, la mediana de 5 de cada uno.

## Errores comunes

Agregar solo una sal al SHA-256: sigue siendo rápido. La sal se guarda al lado del hash, así que quien copia la tabla también la tiene, y el ataque del verificador también la usa. Buscar con `WHERE password = ?`: con una sal, cada cálculo da otro texto, así que lee la fila y compara. "ImportError" con el nombre `hash_password`: algún archivo todavía lo importa de `app.database`. Subir el costo sin medir: cada inicio de sesión también lo usa, y muchos a la vez pueden ocupar el servidor.

## Seguridad

En un servicio real, copia la base de datos antes de un cambio como este y pruébalo primero en la copia. Esa copia todavía tiene los hashes rápidos. Guárdala cerrada y bórrala cuando la versión nueva esté confirmada. Las copias de seguridad más viejas también los tienen.

## Actividad guiada

1. Un atacante tiene la tabla de 1000 personas y una lista de 10 millones de contraseñas. Con tus dos medidas, y un procesador, calcula el tiempo para probar la lista entera contra todos, antes y después. Luego calcula el tiempo para probar solo las 1000 más comunes contra Ana. ¿Qué dice el último número?
2. Un colega llama a `connection.commit()` después de cada persona dentro de `upgrade`, "para ahorrar memoria". El equipo se detiene a la mitad. Predice qué pasa en el próximo inicio, y a quién.
3. El próximo año, los equipos son más rápidos. Escribe una prueba que sube `COST` a 5, inicia sesión como Ana y muestra que solo cambió su contraseña.

Compara con la [respuesta](../answers/README.es.md#actualizar-contraseñas-guardadas).

## Resumen

Guarda las contraseñas con un hash lento, una sal para cada persona y los números del cálculo. Envuelve los hashes viejos hoy, en una transacción, y guarda la forma directa en el próximo inicio de sesión. Los hashes lentos ganan tiempo. No salvan una contraseña que todos prueban primero.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Hash, firma o cifrado](../choosing-the-right-tool/README.es.md) · [Siguiente: Números que nadie adivina](../numbers-nobody-can-guess/README.es.md)

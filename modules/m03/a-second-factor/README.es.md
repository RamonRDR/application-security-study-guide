# Un segundo factor

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Añadir códigos temporales al inicio de sesión y explicar qué ataques aún pasan

## Prerrequisitos

[Recuperación segura de contraseña](../safe-password-reset/README.es.md).

## Conceptos

Ana usó la misma contraseña en otro sitio, y ese sitio la filtró. Ahora alguien la escribe en Stockgate y acierta al primer intento. El límite de intentos ve un inicio de sesión, y es correcto. Una contraseña solo demuestra que alguien la conoce.

Un segundo factor pide algo de otro tipo: aquí, algo que Ana tiene. Su teléfono y el portal comparten un secreto. Cada 30 segundos, los dos calculan los mismos seis dígitos a partir del secreto y de la hora. Eso es TOTP, de la [RFC 6238](https://datatracker.ietf.org/doc/html/rfc6238), y ningún mensaje viaja entre ellos.

Cuatro decisiones hacen que funcione:

- **Los relojes difieren.** El portal acepta el paso actual y sus dos vecinos.
- **Cada paso sirve una vez.** Quien ve el código por encima del hombro de Ana no puede usarlo después de ella. El estándar lo exige.
- **Seis dígitos necesitan un límite.** Los cinco intentos de la primera lección también cuentan aquí.
- **Un formulario, una respuesta.** Si el portal dijera "ahora el código", le confirmaría al atacante que la contraseña es correcta.

Algunos ataques todavía pasan. Una página falsa puede pedirle a Ana la contraseña y el código, y usar los dos en ese momento. El código no sabe qué página lo pidió. Una sesión robada no necesita ningún inicio de sesión. Las passkeys resisten a la página falsa: el navegador liga cada clave a la dirección del sitio verdadero y no la ofrece a otro. El NIST llama a esto resistencia al phishing, y dice que los códigos escritos a mano [no la tienen](https://pages.nist.gov/800-63-4/sp800-63b/authenticators).

## Ejemplos

Crea `app/codes.py`:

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

En `app/access.py`, importa `use_code` y cambia el comienzo de `login`, hasta la línea del `raise`:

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

Las páginas que lo activan y desactivan están listas en la etapa 0.3. Léelas y cópialas:

```bash
cp ../application-security-study-guide/stockgate/0.3/app/second_factor.py app/
cp ../application-security-study-guide/stockgate/0.3/app/templates/second_factor.html app/templates/
cp ../application-security-study-guide/stockgate/0.3/app/templates/login.html app/templates/
cp ../application-security-study-guide/stockgate/0.3/app/templates/base.html app/templates/
```

En `app/database.py`, la tabla `people` tiene tres columnas nuevas, y `prepare` nombra las que llena:

```sql
CREATE TABLE people (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, company TEXT NOT NULL,
                     role TEXT NOT NULL, phone TEXT NOT NULL, greeting TEXT NOT NULL, password TEXT NOT NULL,
                     second_factor TEXT, new_second_factor TEXT, last_step INTEGER NOT NULL DEFAULT 0);
```

```python
        connection.executemany("INSERT INTO people (id, name, company, role, phone, greeting, password)"
                               " VALUES (?, ?, ?, ?, ?, ?, ?)", people)
```

En `app/main.py`, importa `second_factor` junto con los otros módulos de `app` y añádelo a la lista de routers:

```python
    for module in (access, second_factor, people, orders, partners):
```

Borra la carpeta `data`, inicia el portal, abre "Second factor" como Ana y pulsa "Start". Puedes escribir el secreto en una aplicación de códigos. Sin teléfono, este comando, en otra terminal, hace su trabajo, con tu secreto en lugar de `SECRET`:

```bash
python -c "import time; from app.codes import code_at; print(code_at('SECRET', int(time.time()) // 30))"
```

## Resultados esperados

Después de activarlo, enviamos cinco inicios de sesión como Ana al portal en marcha: la contraseña correcta con el código que acababa de activarlo, sin código, una contraseña equivocada y, 31 segundos después, la contraseña correcta con un código nuevo, dos veces. Este es el estado de cada uno:

```text
401 401 401 303 401
```

Los cuatro rechazos tienen el mismo texto, `Wrong name, password or code`. El primero y el último son códigos ya usados. Ahora el módulo entero:

```bash
python ../application-security-study-guide/practice/check.py M03
```

```text
5 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

## Errores comunes

Activarlo antes de que la persona demuestre que el teléfono tiene el secreto: un error y la cuenta queda cerrada. Dejar que una sesión lo desactive sin código: una cookie robada quita la protección. Aceptar muchos pasos "para ayudar": cada uno da otra oportunidad a un intento. Un código que nunca funciona: revisa el reloj de la máquina.

## Seguridad

El portal debe leer el secreto para calcular, así que no puede guardar solo un hash. Una copia de la base de datos lo revela, y esa es una razón para proteger el archivo. El comando de arriba deja el secreto en el historial de la terminal: usa solo uno de la práctica.

## Actividad guiada

1. Di si cada ataque todavía pasa, y por qué: (a) la contraseña se filtró de otro sitio; (b) alguien lee el código por encima del hombro de Ana y lo usa 10 segundos después de que ella entra; (c) una página falsa pide la contraseña y el código y los usa al momento; (d) alguien copia la cookie de sesión de una computadora abierta; (e) alguien toma el buzón de Ana y usa la recuperación.
2. Ana pierde su teléfono. ¿Qué puede hacer en este portal? Propón dos formas de recuperación, y di cómo intentaría usar cada una un atacante.
3. Compara tu trabajo con la etapa: copia `tests/test_identity.py` de `stockgate/0.3/tests` a tu carpeta `tests` y ejecuta todas las pruebas. Una falla. ¿Cuál, y muestra un fallo de tu portal?

Compara con la [respuesta](../answers/README.es.md#un-segundo-factor).

## Resumen

Un segundo factor detiene a quien solo tiene la contraseña. Da a cada código un solo uso, vida corta y un límite, y una sola respuesta para todos los errores. No detiene una página falsa que actúa al momento, ni una sesión robada. Las passkeys detienen la primera, y el cuidado con las sesiones limita la segunda.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Recuperación segura de contraseña](../safe-password-reset/README.es.md) · [Siguiente: Errores comunes con JWT](../mistakes-with-jwt/README.es.md)

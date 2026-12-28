# Recuperación segura de contraseña

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Crear una recuperación con un código aleatorio que vence, sirve una vez y no revela nada

## Prerrequisitos

[Terminar una sesión](../ending-a-session/README.es.md).

## Conceptos

"Olvidé mi contraseña" es un segundo inicio de sesión. Quien tiene el código entra sin la contraseña, así que el código merece el mismo cuidado. En Stockgate los códigos también son 1, 2, 3. Ana pide un código para sí y recibe el 1. Después pide uno a nombre de Carla y sabe, sin verlo, que es el 2.

Un código aleatorio cierra esa puerta, y una buena recuperación tiene más reglas. Cada una responde a una pregunta:

| Y si | Regla |
|---|---|
| ¿Alguien intenta adivinar el código? | 256 bits aleatorios, como en la sesión |
| ¿Alguien lee una copia de la base de datos? | Solo se guarda el hash |
| ¿Alguien encuentra un mensaje viejo? | Sirve 15 minutos y una vez, y un código nuevo cancela el anterior |
| ¿Alguien quiere saber quién tiene cuenta? | La respuesta es igual para cualquier nombre |
| ¿Alguien llena el buzón de Ana? | Un límite de solicitudes por nombre y dirección |
| ¿No fue Ana quien la cambió? | Un mensaje le avisa, y todas las sesiones terminan |

La recuperación tampoco inicia sesión por sí sola. La persona va a la página de inicio de sesión y pasa por todas sus comprobaciones, incluido el segundo factor de la próxima lección.

## Ejemplos

La demostración, en `tests/test_security.py`. Las dos primeras funciones son auxiliares:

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

En `app/database.py`, la tabla cambia:

```sql
CREATE TABLE reset_codes (code TEXT PRIMARY KEY, person INTEGER NOT NULL REFERENCES people,
                          expires INTEGER NOT NULL);
```

En `app/access.py`, cambia los imports y reemplaza las dos funciones:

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

Borra la carpeta `data`, ejecuta las pruebas y pregunta al verificador por `predictable-reset-code`.

## Resultados esperados

Antes de la corrección, el código `2` cambia la contraseña de Carla, y un código nunca envejece:

```text
E       AssertionError: assert 200 == 400
E        +  where 200 = change(<starlette.testclient.TestClient object at 0x7f6921a3cc80>, '2')
```

Después de ella, las dos pruebas pasan, y el verificador muestra:

```text
1 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

Fíjate en el 422 de una contraseña débil. El primer comando ya borró el código, pero el error deshace la petición entera, así que la persona puede intentarlo de nuevo con el mismo código. La transacción que descartaba la cuenta de intentos en la primera lección te ayuda aquí.

## Errores comunes

"Este nombre no existe": ayuda a Ana, y también a quien arma una lista de cuentas. Las mismas palabras con un tiempo distinto: si solo un nombre real espera el envío de un correo, la demora da la respuesta. Envíalo después, fuera de la petición. Leer el código primero y borrarlo después: dos peticiones al mismo tiempo pueden leerlo las dos. Preguntas de seguridad, como el nombre de una mascota: otras personas saben las respuestas.

## Seguridad

El buzón de Stockgate es una página del portal, así que no se envía nada a nadie. Nunca pruebes la recuperación de un servicio real con el nombre de otra persona: esa persona recibe un mensaje que parece un ataque, porque lo es.

## Actividad guiada

1. Escribe tres pruebas: el código funciona una vez, una contraseña débil no lo gasta, y `ana` y `nobody` reciben las mismas respuestas en seis peticiones a `/forgot`.
2. Revisa este diseño de otro equipo. Encuentra al menos cinco problemas y di qué podría hacer alguien con cada uno:

```text
1. The person types the email. If it is unknown, the page says "We do not know this email".
2. The service sends a code of 6 digits, valid for 24 hours. The form accepts any number of tries.
3. The log has the line "reset code 482913 sent to ana@example.com".
4. With the right code, the person chooses a password and is logged in at once.
5. The other sessions stay open, so that nobody loses work.
```

3. Tu formulario `/reset` no tiene límite de intentos, a propósito. ¿Por qué es aceptable aquí, y no en el diseño de arriba?

Compara con la [respuesta](../answers/README.es.md#recuperación-segura-de-contraseña).

## Resumen

Trata la recuperación como un inicio de sesión. El código es aleatorio, se guarda como hash, dura poco y se usa una vez. La respuesta no dice nada sobre quién existe. Al final, las sesiones se cierran, la persona recibe un aviso, y el inicio de sesión hace su trabajo normal.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Terminar una sesión](../ending-a-session/README.es.md) · [Siguiente: Un segundo factor](../a-second-factor/README.es.md)

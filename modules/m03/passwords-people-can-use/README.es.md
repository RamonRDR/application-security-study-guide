# Contraseñas que la gente puede usar

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Escribir una regla de contraseñas basada en longitud y filtraciones conocidas, no en símbolos

## Prerrequisitos

[Limitar los intentos de contraseña](../limiting-password-guesses/README.es.md).

## Conceptos

"Al menos 8 caracteres, con una mayúscula, un número y un símbolo, y cambiarla cada 90 días." Casi todos responden a esta regla de la misma manera: `Password1!` y, tres meses después, `Password2!`. La regla se cumple, y el atacante conoce el truco. La persona se molesta y no gana nada.

La recomendación actual del NIST, el instituto de estándares de Estados Unidos, está en la [SP 800-63B-4](https://pages.nist.gov/800-63-4/sp800-63b/authenticators). Para un servicio, los puntos principales son:

- Al menos 15 caracteres cuando la contraseña es la única prueba, y al menos 8 cuando siempre hay un segundo factor.
- Ninguna regla sobre mayúsculas, números o símbolos.
- Ningún cambio por calendario. Pide una contraseña nueva cuando haya evidencia de que se expuso.
- Compara la contraseña nueva completa con una lista de contraseñas comunes y filtradas.
- Acepta contraseñas largas, de 64 caracteres o más, y deja que los gestores de contraseñas llenen el campo.

¿De dónde sale la lista? El servicio Have I Been Pwned permite que un programa pregunte por una contraseña filtrada sin enviarla. El programa calcula el SHA-1 de la contraseña y envía solo los 5 primeros caracteres. La [respuesta](https://haveibeenpwned.com/API/v3) trae el resto de cada hash conocido que empieza así, y el programa busca el suyo en casa. El servicio conoce un grupo de muchas contraseñas, y no por cuál preguntaste. Esa idea se llama k-anonimato.

Stockgate no lo llama, porque la práctica no sale de tu máquina. Tiene una lista diminuta, solo para mostrar el lugar de la comprobación.

## Ejemplos

El único lugar donde una persona elige una contraseña es la recuperación. Añade la demostración a `tests/test_security.py`:

```python
def test_a_reset_refuses_a_short_password(visitor, log_in):
    ana = log_in("ana")
    visitor.post("/forgot", data={"name": "ana"})
    code = ana.get("/mail").text.split("Your reset code is ")[1].split("<")[0]
    assert visitor.post("/reset", data={"code": code, "password": "Ab1!"}).status_code == 422
    assert visitor.post("/reset", data={"code": code, "password": "blue pallets sing"}).status_code == 200
```

Crea `app/passwords.py`:

```python
"""The rule for a new password: long, and not one that everybody tries first."""
SHORTEST, LONGEST = 15, 128
# A small sample for the practice. A real service compares with a list of leaked passwords.
COMMON = {"passwordpassword", "password12345678", "123456789012345", "1234567890123456", "qwertyuiopasdfgh",
          "aaaaaaaaaaaaaaa", "letmeinletmein1", "iloveyouiloveyou"}


def problem_with(password: str, name: str) -> str | None:
    """Return what is wrong with the password, or None. It asks for no symbol, number or capital letter."""
    if len(password) < SHORTEST:
        return f"The password needs at least {SHORTEST} characters. A sentence works well"
    if len(password) > LONGEST:
        return f"The password has more than {LONGEST} characters"
    simple = password.casefold()
    if simple in COMMON or len(set(simple)) < 4:
        return "This password is one of the first that an attacker tries"
    if simple.replace(name.casefold(), "").replace("stockgate", "").strip(" -_.0123456789") == "":
        return "This password has only your name, the name of the portal and numbers"
    return None
```

En `app/access.py`, impórtala y reemplaza la función `reset`:

```python
from app.passwords import problem_with


@router.post("/reset")
def reset(db: Database, code: Annotated[str, Form()], password: Annotated[str, Form()]) -> Response:
    found = db.execute("SELECT person FROM reset_codes WHERE code = ?", (code,)).fetchone()
    if found is None:
        raise HTTPException(400, "Unknown code")
    person = db.execute("SELECT * FROM people WHERE id = ?", (found["person"],)).fetchone()
    problem = problem_with(password, person["name"])
    if problem is not None:
        raise HTTPException(422, problem)
    db.execute("UPDATE people SET password = ? WHERE id = ?", (hash_password(password), person["id"]))
    db.execute("DELETE FROM reset_codes WHERE person = ?", (person["id"],))
    return go_to("/login")
```

Una prueba antigua ahora se rompe por una buena razón: `test_password_reset`, en `tests/test_portal.py`, usa `a new password`, con 14 caracteres. Cámbiala por `a much longer password` en los dos lugares. La regla cambió, así que la prueba cambia con ella.

## Resultados esperados

Antes de la corrección, el portal acepta cuatro caracteres, con mayúscula, número y símbolo:

```text
E       AssertionError: assert 200 == 422
```

Después de ella, todas las pruebas pasan. Para ver la idea de los 5 caracteres sin usar la red, ejecuta esto con una contraseña que todos conocen:

```bash
python -c "import hashlib; h = hashlib.sha1(b'password').hexdigest().upper(); print(h[:5], h[5:])"
```

```text
5BAA6 1E4C9B93F3F0682250B6CF8331B7EE68FD8
```

Un programa enviaría `5BAA6` y buscaría la segunda parte en la respuesta.

## Errores comunes

Añadir "solo un símbolo" a la regla: volviste a `Password1!`. Rechazar espacios: una frase es fácil de recordar, y los tiene. Cortar una contraseña larga sin avisar: la persona cree en una contraseña que no es la guardada. Leer el SHA-1 de aquí como una forma de guardar contraseñas: es solo un índice para buscar en una lista pública. El módulo M06 corrige cómo las guarda el portal.

## Seguridad

No pruebes tus contraseñas reales con los comandos de esta lección: la terminal guarda un historial. Y nunca escribas en el registro una contraseña rechazada, porque muchas veces es la contraseña correcta de otro sitio.

## Actividad guiada

1. Di cuáles de estas contraseñas acepta el portal para Ana, y por qué: `Tr0ub4dor&3`, `a rainy day in may`, `Password12345678`, `abababababababab`, `ana-stockgate-2026`, `stockgate password`. Después crea `try_passwords.py` en `my-stockgate` y comprueba:

```python
from app.passwords import problem_with

for password in ("Tr0ub4dor&3", "a rainy day in may", "Password12345678",
                 "abababababababab", "ana-stockgate-2026", "stockgate password"):
    print(password, "|", problem_with(password, "ana"))
```

2. Una de las aceptadas es una mala contraseña. ¿Cuál? ¿Qué la detectaría en un servicio real?
3. Reescribe esta política y da la razón de cada cambio: "De 8 a 16 caracteres, con un símbolo. Cámbiala cada 90 días. Por tu seguridad, está prohibido pegar."

Compara con la [respuesta](../answers/README.es.md#contraseñas-que-la-gente-puede-usar).

## Resumen

Pide longitud, rechaza las contraseñas que los atacantes ya conocen y deja el resto a la persona. No exijas símbolos y no fuerces un cambio sin motivo. Una regla que la gente puede cumplir es parte de la defensa.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Limitar los intentos de contraseña](../limiting-password-guesses/README.es.md) · [Siguiente: Identificadores de sesión](../session-identifiers/README.es.md)

# Sesiones y tokens

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Lo que el navegador lleva después del inicio de sesión, cómo lo protege cada atributo de la cookie y cómo deja de funcionar.

## Session Identifier

Un texto aleatorio que dice quién está pidiendo. Para el servidor, quien lo tiene es esa persona, así que nadie debe poder adivinarlo.

**Forma**

```python
token = secrets.token_urlsafe(32)
```

**Ejemplo**

```python
token = secrets.token_urlsafe(32)
db.execute("INSERT INTO sessions (id, person, started, seen) VALUES (?, ?, ?, ?)",
           (hash_token(token), person, clock.now(), clock.now()))
```

**Cuidado:** No lo construyas con el nombre, un contador o el reloj, ni siquiera detrás de un hash. Nunca lo pongas en una dirección: las direcciones quedan en los logs y en el historial.

**Aprende:** [Identificadores de sesión](../../modules/m03/session-identifiers/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

## Session Token Hash

Guarda solo el hash del identificador, para que una copia de la base de datos no abra ninguna sesión.

**Forma**

```text
browser: the token          database: sha256(token)
```

**Ejemplo**

```python
def hash_token(token: str) -> str:
    """A fast hash is enough here, because nobody can guess 256 random bits. Passwords are different."""
    return hashlib.sha256(token.encode()).hexdigest()
```

**Cuidado:** Un hash rápido sirve solo para un valor aleatorio largo. No copies esta función para contraseñas.

**Aprende:** [Identificadores de sesión](../../modules/m03/session-identifiers/README.es.md) · [Documentación](https://docs.python.org/3/library/secrets.html)

## Session Renewal at Login

Crea un identificador nuevo en cada inicio de sesión y termina el anterior. Detiene la fijación de sesión, en la que un atacante planta un identificador conocido y espera.

**Forma**

```text
login accepted: end the old session, create another identifier, send the new cookie
```

**Ejemplo**

```python
def start(db: sqlite3.Connection, request: Request, response: Response, person: int) -> None:
    """Every login has a new identifier, and the old one of this browser stops working."""
    end(db, request)
    token = secrets.token_urlsafe(32)
```

**Cuidado:** Nunca aceptes un identificador que el servidor no creó. Si tu sistema tiene visitantes con sesión, renuévala cuando inician sesión.

**Aprende:** [Identificadores de sesión](../../modules/m03/session-identifiers/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

## HttpOnly

Le dice al navegador que no muestre la cookie a los scripts, para que un script en la página no pueda copiarla y llevársela.

**Forma**

```http
Set-Cookie: name=value; HttpOnly
```

**Ejemplo**

```python
response.set_cookie(COOKIE, token, httponly=True, samesite="lax", secure=os.environ.get("STOCKGATE_HTTPS") == "1")
```

**Cuidado:** No evita XSS. El script sigue en la página y hace peticiones, y el navegador incluye la cookie en ellas.

**Aprende:** [Proteger la cookie de sesión](../../modules/m03/protecting-the-session-cookie/README.es.md) · [Documentación](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)

## Secure

Envía la cookie solo por HTTPS, para que alguien en la red no la lea.

**Forma**

```http
Set-Cookie: name=value; Secure
```

**Ejemplo**

```python
# Over HTTPS, set STOCKGATE_HTTPS=1 and the browser never sends the cookie without encryption.
secure = os.environ.get("STOCKGATE_HTTPS") == "1"
```

**Cuidado:** En una dirección `http` común, el navegador rechaza la cookie, y el inicio de sesión parece no funcionar. Corrige la dirección, y no quites el atributo.

**Aprende:** [Proteger la cookie de sesión](../../modules/m03/protecting-the-session-cookie/README.es.md) · [Documentación](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)

## SameSite

Decide si la cookie viaja en peticiones que empiezan en otro sitio. Con `Lax`, un enlace la lleva y un formulario enviado por POST no.

**Forma**

```http
Set-Cookie: name=value; SameSite=Strict
Set-Cookie: name=value; SameSite=Lax
Set-Cookie: name=value; SameSite=None; Secure
```

**Ejemplo**

```http
Set-Cookie: stockgate_session=...; HttpOnly; Path=/; SameSite=lax
```

**Cuidado:** Un sitio es más amplio que un origen: otro subdominio es el mismo sitio. Úsalo junto con una comprobación del formulario, y nunca cambies datos con GET.

**Aprende:** [Proteger la cookie de sesión](../../modules/m03/protecting-the-session-cookie/README.es.md) · [Documentación](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)

## Session Expiration

Termina una sesión tras un tiempo sin uso y tras un tiempo total, para que una olvidada o robada no viva para siempre.

**Forma**

```text
valid = seen less than IDLE ago, and started less than LONGEST ago
```

**Ejemplo**

```python
IDLE = 30 * 60
LONGEST = 8 * 60 * 60
```

**Cuidado:** El tiempo cuenta en el servidor. Un vencimiento solo en la cookie es un pedido al navegador, y una copia de la cookie no obedece.

**Aprende:** [Terminar una sesión](../../modules/m03/ending-a-session/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

## Session Revocation

Borra la sesión en el servidor en el logout, y todas las sesiones de una persona cuando cambia la contraseña.

**Forma**

```sql
DELETE FROM sessions WHERE id = :hash_of_the_token;
DELETE FROM sessions WHERE person = :person;
```

**Ejemplo**

```python
def end_all(db: sqlite3.Connection, person: int) -> None:
    db.execute("DELETE FROM sessions WHERE person = ?", (person,))
```

**Cuidado:** Borrar solo la cookie deja la sesión abierta para quien tiene una copia. Demuestra el logout con la cookie anterior, y no con el navegador.

**Aprende:** [Terminar una sesión](../../modules/m03/ending-a-session/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

## JWT Validation

Comprueba que un token firmado usa el algoritmo esperado, tiene la firma correcta, viene del emisor correcto, es para este servicio y no venció.

**Forma**

```text
algorithm fixed in the code, then the signature, then iss, aud and exp
```

**Ejemplo**

```python
if claims["iss"] != ISSUER or claims["aud"] != AUDIENCE:
    raise BadToken("not from the portal or not for this service")
if claims["exp"] <= now:
    raise BadToken("expired")
```

**Cuidado:** Nunca tomes el algoritmo del token. En código real usa una biblioteca mantenida, y dile los algoritmos, la audiencia y el emisor. Un token vale hasta que vence, incluso después de un logout.

**Aprende:** [Errores comunes con JWT](../../modules/m03/mistakes-with-jwt/README.es.md) · [Documentación](https://datatracker.ietf.org/doc/html/rfc8725)

---

[Guía](../../docs/localized/README.es.md) · [Referencia](../README.es.md) · [Anterior: Contraseñas e inicio de sesión](../passwords-and-login/README.es.md) · [Siguiente: Patrones de control de acceso](../access-control-patterns/README.es.md)

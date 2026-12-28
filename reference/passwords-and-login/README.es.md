# Contraseñas e inicio de sesión

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Cómo guardar una contraseña, frenar los intentos, recuperar una cuenta y pedir un segundo factor.

## hashlib.scrypt

Calcula un hash de contraseña lento y que gasta memoria a propósito, para que cada intento sobre una base de datos robada cueste tiempo.

**Forma**

```python
hashlib.scrypt(password, salt=salt, n=cost, r=blocks, p=times, maxmem=limit, dklen=length)
```

**Ejemplo**

```python
# 2**COST rounds of 8 blocks, 5 times: 16 MB of memory and some tenths of a second for each try.
COST, BLOCKS, TIMES = 14, 8, 5


def scrypt(text: str, salt: str, cost: int, blocks: int, times: int) -> str:
    return hashlib.scrypt(text.encode(), salt=bytes.fromhex(salt), n=2**cost, r=blocks, p=times,
                          maxmem=256 * blocks * 2**cost, dklen=32).hex()
```

**Cuidado:** Usa una sal aleatoria nueva para cada contraseña, y guarda los números junto con el hash. SHA-256 solo es rápido, así que aquí está mal incluso con una sal.

**Aprende:** [Actualizar contraseñas guardadas](../../modules/m06/upgrading-stored-passwords/README.es.md) · [Documentación](https://docs.python.org/3/library/hashlib.html)

## Password Hash Upgrade

Pasa los hashes rápidos antiguos a uno lento sin pedir contraseñas nuevas: envuélvelos todos hoy, y guarda la forma directa en el próximo inicio de sesión.

**Forma**

```text
today:            slow_hash(old_hash), for everyone
at the next login: slow_hash(password), for the person who entered
```

**Ejemplo**

```python
if is_old(person["password"]):
    # Only now the portal knows the password, so this is the moment to store it in the new way.
    db.execute("UPDATE people SET password = ? WHERE id = ?", (hash_password(password), person["id"]))
```

**Cuidado:** Envuelve a todos en una sola transacción. Si la actualización se detiene a la mitad y se ejecuta otra vez, algunos hashes se envuelven dos veces y la contraseña correcta se rechaza.

**Aprende:** [Actualizar contraseñas guardadas](../../modules/m06/upgrading-stored-passwords/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)

## Password Length Rule

Pide longitud y no símbolos, porque una frase larga es más fácil de recordar y más difícil de adivinar.

**Forma**

```text
at least 15 characters when the password is the only factor
accept at least 64, with spaces
no rule about symbols, and no change without a reason
```

**Ejemplo**

```python
SHORTEST, LONGEST = 15, 128
if len(password) < SHORTEST:
    problem = f"The password needs at least {SHORTEST} characters. A sentence works well"
```

**Cuidado:** Aplica la regla cuando se crea o se cambia una contraseña. En el inicio de sesión, acepta las antiguas, o quien tiene una contraseña corta se queda afuera.

**Aprende:** [Contraseñas que la gente puede usar](../../modules/m03/passwords-people-can-use/README.es.md) · [Documentación](https://pages.nist.gov/800-63-4/sp800-63b.html)

## Common Password Blocklist

Rechaza las contraseñas que los atacantes prueban primero, porque la longitud sola acepta `passwordpassword`.

**Forma**

```python
if password.casefold() in COMMON:
    problem = "a sentence that says why, so that the person can choose another"
```

**Ejemplo**

```python
simple = password.casefold()
if simple in COMMON or len(set(simple)) < 4:
    problem = "This password is one of the first that an attacker tries"
```

**Cuidado:** Compara la contraseña completa, y no partes de ella. La lista de Stockgate es una muestra pequeña: un servicio real usa una lista de contraseñas filtradas.

**Aprende:** [Contraseñas que la gente puede usar](../../modules/m03/passwords-people-can-use/README.es.md) · [Documentación](https://pages.nist.gov/800-63-4/sp800-63b.html)

## Login Attempt Limit

Cuenta los intentos por nombre y dirección, y responde 429 con el tiempo de espera cuando fueron demasiados.

**Forma**

```http
HTTP/1.1 429 Too Many Requests
Retry-After: seconds
```

**Ejemplo**

```python
if total > TRIES:
    db.rollback()
    wait = first + WINDOW - clock.now()
    raise HTTPException(429, "Too many tries. Wait and try again", {"Retry-After": str(wait)})
```

**Cuidado:** Cuenta antes de comprobar la contraseña, o muchas peticiones al mismo tiempo pasan juntas. Una cuenta solo por nombre deja que un extraño bloquee a quien es dueño, y esta no detiene a muchas máquinas.

**Aprende:** [Limitar los intentos de contraseña](../../modules/m03/limiting-password-guesses/README.es.md) · [Documentación](https://datatracker.ietf.org/doc/html/rfc6585)

## Same Answer for Every Login Mistake

Oculta qué nombres existen, en el texto de la respuesta y en el tiempo que tarda.

**Forma**

```text
wrong name, wrong password or wrong code: the same status, the same text and the same work
```

**Ejemplo**

```python
def check_password(password: str, stored: str | None) -> bool:
    """Without a stored password the work is the same, so the time does not tell which names exist."""
    kind, cost, blocks, times, salt, expected = (stored or NOBODY).split("$")
    text = hashlib.sha256(password.encode()).hexdigest() if kind == "scrypt-of-sha256" else password
    same = hmac.compare_digest(scrypt(text, salt, int(cost), int(blocks), int(times)), expected)
    return same and stored is not None
```

**Cuidado:** La recuperación de contraseña y la página que crea una cuenta pueden contar el mismo secreto. Dales también una sola respuesta.

**Aprende:** [Un segundo factor](../../modules/m03/a-second-factor/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)

## Password Reset Code

Deja que una persona entre sin la contraseña anterior, así que pide el cuidado de un inicio de sesión: aleatorio, de vida corta y usado una vez.

**Forma**

```python
code = secrets.token_urlsafe(32)
```

**Ejemplo**

```python
# Deleting and reading in one command: two requests at the same time cannot use the same code.
found = db.execute("DELETE FROM reset_codes WHERE code = ? AND expires > ? RETURNING person",
                   (sessions.hash_token(code), clock.now())).fetchone()
```

**Cuidado:** Guarda solo el hash del código. Al final, cierra todas las sesiones de la persona y envía un mensaje sobre el cambio.

**Aprende:** [Recuperación segura de contraseña](../../modules/m03/safe-password-reset/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html)

## TOTP Code

Pide seis dígitos que cambian cada 30 segundos, para que una contraseña robada no baste.

**Forma**

```text
code = six digits of HMAC(secret, time in seconds // 30)
```

**Ejemplo**

```python
changed = db.execute("UPDATE people SET last_step = ? WHERE id = ? AND last_step < ?", (step, person, step))
```

**Cuidado:** Cada código funciona una vez, y los intentos tienen límite. No detiene una página falsa que envía el código al momento a la verdadera.

**Aprende:** [Un segundo factor](../../modules/m03/a-second-factor/README.es.md) · [Documentación](https://datatracker.ietf.org/doc/html/rfc6238)

---

[Guía](../../docs/localized/README.es.md) · [Referencia](../README.es.md) · [Anterior: Defensas contra inyección](../injection-defenses/README.es.md) · [Siguiente: Sesiones y tokens](../sessions-and-tokens/README.es.md)

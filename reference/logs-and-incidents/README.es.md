# Logs e incidentes

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Qué anotar, a quién avisar y qué hacer, en orden, cuando algo salió mal.

## Security Event Log

Registra qué pasó, cuándo, desde dónde y con quién, en una línea de JSON por cada evento.

**Forma**

```json
{"at": "time in UTC", "event": "name of the event", "who": "person", "from": "address"}
```

**Ejemplo**

```json
{"at": "2026-12-28T19:44:12+00:00", "event": "login_accepted", "who": "ana", "from": "127.0.0.1"}
```

**Cuidado:** Nunca escribas una contraseña, un código, un token o el texto de un formulario. La gente escribe la contraseña en el campo del nombre, así que escribe un nombre solo cuando existe.

**Aprende:** [Eventos que merecen una alerta](../../modules/m08/events-worth-an-alert/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

## Error Reference

Le da al visitante una frase corta y una referencia aleatoria, mientras los detalles quedan en el log con la misma referencia.

**Forma**

```text
visitor: Something went wrong. Reference: 8 random characters
log:     the same reference, the address and the whole error
```

**Ejemplo**

```python
reference = secrets.token_hex(4)
record(request, "internal_error", reference=reference)
log.exception("error %s in %s %r", reference, request.method, request.url.path)
```

**Cuidado:** Trata en un solo lugar todo error inesperado. Escribe un texto del visitante con `%r`, o en JSON, para que un salto de línea no cree una línea falsa en el log.

**Aprende:** [Errores que hablan de más](../../modules/m02/errors-that-say-too-much/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html)

## Alert Rule

Convierte eventos en una frase con la que una persona puede actuar: una historia de ataque, un número, un tiempo y una primera acción.

**Forma**

```text
when N events of this kind happen in M minutes: who or where, and what to do first
```

**Ejemplo**

```python
tries = sum(event in refused for event in group)
if group[-1]["event"] == "login_accepted" and tries >= 4:
    found.append(f"{name} entered after {tries} refused logins. Ask {name} by another channel, and end the sessions")
```

**Cuidado:** Un número bajo avisa de errores honestos todos los días, y la gente deja de leer. Prueba la regla con un ataque en tu propio equipo y con un día normal.

**Aprende:** [Eventos que merecen una alerta](../../modules/m08/events-worth-an-alert/README.es.md) · [Documentación](https://top10.owasp.org/2025/A09_2025-Security_Logging_and_Alerting_Failures/)

## Data Retention

Borra los datos que ya no tienen uso. Lo que el sistema no guarda, nadie puede copiarlo.

**Forma**

```sql
DELETE FROM table WHERE at <= :now - :time_to_keep
```

**Ejemplo**

```python
LETTERS_LAST = 30 * 24 * 60 * 60
db.execute("DELETE FROM mail WHERE at <= ?", (now - LETTERS_LAST,))
```

**Cuidado:** Un plazo que ningún código aplica no existe. Los logs y las copias de seguridad también necesitan uno, y una ley puede pedirte guardar algunos datos: decide con quien responde por esto.

**Aprende:** [Guardar menos datos personales](../../modules/m06/keeping-less-personal-data/README.es.md) · [Documentación](https://csrc.nist.gov/pubs/sp/800/122/final)

## security.txt

Un archivo en una dirección conocida que le dice a una persona que encontró un fallo dónde avisar.

**Forma**

```text
https://portal.example/.well-known/security.txt

Contact: required, one or more
Expires: required, only one
Policy:  optional, the page with the rules
```

**Ejemplo**

```text
Contact: mailto:security@nortefrio.example
Expires: 2027-06-30T00:00:00Z
Policy: https://nortefrio.example/security
```

**Cuidado:** El ejemplo es inventado. Después de la fecha de `Expires`, la gente no debería confiar en el archivo, así que pon su renovación en un calendario. Una dirección que nadie lee es peor que ninguna.

**Aprende:** [Recibir el aviso de un fallo](../../modules/m08/receiving-a-report/README.es.md) · [Documentación](https://datatracker.ietf.org/doc/html/rfc9116)

## Evidence Copy

Copia los logs y la base de datos antes de cualquier cambio, y anota el hash de cada copia, para que después puedas mostrar que es la misma.

**Forma**

```text
copy, calculate the hash, write the time and who copied, keep it where the system cannot write
```

**Ejemplo**

```bash
python -c "import sqlite3; sqlite3.connect('data/stockgate.db').execute('VACUUM INTO ?', ('copy.db',))"
python -c "import hashlib, sys; [print(hashlib.sha256(open(n, 'rb').read()).hexdigest(), n) for n in sys.argv[1:]]" copy.db
```

**Cuidado:** `VACUUM INTO` hace una copia consistente, y las filas borradas no van con ella. Si importan, detén el portal y copia el propio archivo. La copia tiene datos personales: limita quién la lee.

**Aprende:** [Responder a un incidente](../../modules/m08/responding-to-an-incident/README.es.md) · [Documentación](https://www.sqlite.org/lang_vacuum.html)

## Incident Containment

Elige la acción más pequeña que detiene el daño ahora, antes de que termine la búsqueda de la causa.

**Forma**

```text
what happened | first action | what it costs
```

**Ejemplo**

```text
the account of a person is in use | end the sessions, ask for a new password | the person enters again
the key of the feed is known      | take it out of STOCKGATE_FEED_KEYS, restart | the accounting system waits
nobody knows how they entered     | stop the portal | the suppliers do not see their orders
```

**Cuidado:** Copia las evidencias antes, cuando eso lleva minutos. Anota la hora de cada acción, porque el informe la necesita y la memoria falla.

**Aprende:** [Responder a un incidente](../../modules/m08/responding-to-an-incident/README.es.md) · [Documentación](https://csrc.nist.gov/pubs/sp/800/61/r3/final)

## Blameless Incident Report

Cuenta qué pasó, por qué el sistema lo permitió y qué va a cambiar, sin señalar a una persona culpable.

**Forma**

```text
summary, times, what was reached, cause, what helped, what delayed
actions: what, owner, date
```

**Ejemplo**

```text
proven:   the login of Ana was accepted after 6 refusals
probable: someone guessed the password
unknown:  which orders were read, because the log does not record allowed reads
action:   ask for a second factor | owner: the team of the portal | 2027-01-15
```

**Cuidado:** El ejemplo es inventado. Separa lo que está demostrado de lo que es probable. "Alguien se descuidó" no es una causa: pregunta qué dejó que un error llegara a los datos.

**Aprende:** [Responder a un incidente](../../modules/m08/responding-to-an-incident/README.es.md) · [Documentación](https://sre.google/sre-book/postmortem-culture/)

---

[Guía](../../docs/localized/README.es.md) · [Referencia](../README.es.md) · [Anterior: Dependencias y herramientas](../dependencies-and-tools/README.es.md) · [Siguiente: Listas de comprobación para revisión](../review-checklists/README.es.md)

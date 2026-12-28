# Guardar menos datos personales

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Decidir qué datos personales guardar, durante cuánto tiempo y quién puede verlos

## Prerrequisitos

[Un secreto en el historial](../a-secret-in-the-history/README.es.md). Vuelve a `my-stockgate`. **No** borres la carpeta `data`.

## Conceptos

La protección más fuerte para un dato es no tenerlo. Nadie copia una carta que se borró el mes pasado. Toda defensa de esta guía puede fallar un día, y lo que había en la base de datos ese día decide el tamaño del daño.

Un dato personal es cualquier información sobre una persona que se puede identificar. Para cada uno, haz cuatro preguntas: para qué sirve, quién necesita verlo, hasta cuándo, y qué pasa después. Parte de las respuestas para el portal:

| Dato | Para qué | Quién lo ve | Hasta cuándo |
|---|---|---|---|
| Nombres y direcciones en `tries` | Frenar intentos | Nadie, en las páginas | 15 minutos |
| Horas de uso en `sessions` | Saber quién está dentro | Nadie, en las páginas | 8 horas como máximo |
| Cartas en `mail` | Avisar a una persona | Solo esa persona | 30 días, decisión nuestra |

Hoy la última columna es solo un deseo. Una sesión vencida no abre el portal, pero su fila se queda y cuenta cuándo trabajó Ana. Las cartas se quedan para siempre y ni siquiera tienen fecha. Un plazo que ningún código aplica no existe.

Las leyes también lo piden. La [LGPD](https://planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/L13709compilado.htm) de Brasil (artículos 6, 15 y 16) y el [GDPR](https://eur-lex.europa.eu/eli/reg/2016/679/oj) de la Unión Europea (artículo 5) piden una finalidad clara, solo los datos que ella necesita y un final. También tienen casos en los que el dato se debe conservar. Esta lección trata de código y no es asesoría legal: los plazos de un servicio real se deciden con quien responde por esto en la empresa.

## Ejemplos

La demostración, en `tests/test_security.py`. El reloj `moving` es de M03, y `count_rows` cuenta las filas de cuatro tablas:

```python
def count_rows(portal):
    with closing(connect(portal.state.folder)) as db:
        return [db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                for table in ("sessions", "tries", "reset_codes", "mail")]


def test_old_data_is_deleted_at_the_next_login(portal, visitor, log_in, moving):
    log_in("ana")
    visitor.post("/forgot", data={"name": "ana"})
    moving.time += 31 * 24 * 60 * 60
    log_in("bruno")
    assert count_rows(portal) == [1, 0, 0, 0]
```

En `app/database.py`, una carta ahora tiene fecha. Cambia la tabla en `TABLES`, y `FORMAT` a 5:

```sql
CREATE TABLE mail (id INTEGER PRIMARY KEY, person INTEGER NOT NULL REFERENCES people, text TEXT NOT NULL,
                   at INTEGER NOT NULL);
```

Tus datos ya tienen cartas, así que `upgrade` aprende una etapa más. Agrega `from app import clock` al inicio, y esta parte justo antes de `if version != FORMAT`:

```python
        if version == 4:
            # Nobody knows the date of the old letters, so their 30 days start now.
            connection.execute(f"ALTER TABLE mail ADD COLUMN at INTEGER NOT NULL DEFAULT {clock.now()}")
            version = 5
```

Crea `app/retention.py`:

```python
"""Data that has no use any more is deleted. What the portal does not keep, nobody can copy."""
import sqlite3

from app import clock, limits, sessions

LETTERS_LAST = 30 * 24 * 60 * 60


def delete_old(db: sqlite3.Connection) -> None:
    """Run at each login. A real service with many people would do it at a fixed hour."""
    now = clock.now()
    db.execute("DELETE FROM sessions WHERE seen <= ? OR started <= ?", (now - sessions.IDLE, now - sessions.LONGEST))
    db.execute("DELETE FROM tries WHERE at <= ?", (now - limits.WINDOW,))
    db.execute("DELETE FROM reset_codes WHERE expires <= ?", (now,))
    db.execute("DELETE FROM mail WHERE at <= ?", (now - LETTERS_LAST,))
```

En `app/access.py`, agrega `from app.retention import delete_old` y llámala en `login`, justo antes de `response = go_to("/orders")`:

```python
    delete_old(db)
```

Los dos lugares que escriben una carta ahora escriben su fecha. El primero está en `forgot`, y el segundo en `reset`:

```python
        db.execute("INSERT INTO mail (person, text, at) VALUES (?, ?, ?)",
                   (person["id"], f"Your reset code is {code}", clock.now()))
```

```python
    db.execute("INSERT INTO mail (person, text, at) VALUES (?, ?, ?)",
               (person["id"], "Your password was changed", clock.now()))
```

Tu prueba `test_an_old_password_is_protected_before_the_login` arma datos de una etapa anterior, y ahí las cartas no tenían fecha. Agrégale esta línea, encima de la de `PRAGMA user_version = 3`:

```python
        db.execute("ALTER TABLE mail DROP COLUMN at")
```

Ejecuta las pruebas, inicia el portal con tus datos viejos y verifica el módulo:

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py M06
```

## Resultados esperados

Antes de la corrección, la sesión vieja, el código viejo y la carta siguen ahí:

```text
E       assert [2, 0, 1, 1] == [1, 0, 0, 0]
```

Después de ella, solo queda la sesión nueva de Bruno, y el verificador acepta el módulo:

```text
2 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

La etapa 0.6, que viene después de M07, tiene la solución completa de los dos módulos.

## Errores comunes

"duplicate column name: at": la actualización corrió sobre datos que ya tienen la fecha, probablemente en la prueba que tenías que cambiar. "NOT NULL constraint failed: mail.at": uno de los dos lugares no escribe la fecha. Cambiar la primera etapa de `upgrade` en vez de agregar otra: tus datos ya pasaron por ella. Guardar todo "porque puede servir algún día": eso no es una finalidad, y un día alguien lo copia.

## Seguridad

Borrar es difícil de deshacer. En un servicio real, cuenta primero lo que el comando borraría y mira algunas filas. Y una fila borrada todavía puede existir en el espacio libre del archivo, en las copias de seguridad y en los logs, así que cada uno necesita su propio plazo.

## Actividad guiada

1. Continúa la tabla con cuatro líneas más: el teléfono, los comentarios, los documentos de un pedido y el secreto del segundo factor. Lee las plantillas para saber quién ve cada uno. Marca al menos una cosa que cambiarías.
2. La prueba de la lección también pasaría con una función que borra todas las cartas. Escribe la prueba que lo detecta: después de 29 días, la carta sigue ahí.
3. Ana deja Serra Azul. Di qué borras ese día, qué conservas y por qué, y qué se rompe si simplemente borras la fila de Ana en `people`.

Compara con la [respuesta](../answers/README.es.md#guardar-menos-datos-personales).

## Resumen

Para cada dato personal, escribe para qué sirve, quién lo ve y hasta cuándo. Después escribe el código que lo borra a tiempo y una prueba que mueve el reloj. Recuerda las copias. El dato que no tienes no se filtra.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Un secreto en el historial](../a-secret-in-the-history/README.es.md)

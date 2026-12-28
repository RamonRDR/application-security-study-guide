# Servicio de recuperación de contraseña: solución

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Archivos

`ask` solo escribe el nombre en una cola. `deliver` decide todo sobre la persona, después de la respuesta.

[`app/database.py`](../../../practice/m09/password-reset-service/answer/app/database.py)

```diff
@@ -1,3 +1,3 @@
-"""The database and its invented people. This file has parts missing on purpose: the tables of the reset."""
+"""The database and its invented people."""
 import sqlite3
 from collections.abc import Iterator
@@ -12,4 +12,8 @@
 CREATE TABLE people (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, password TEXT NOT NULL);
 CREATE TABLE sessions (token TEXT PRIMARY KEY, person INTEGER NOT NULL REFERENCES people);
+-- The names that somebody typed, until the work after the answer looks at them.
+CREATE TABLE asked (name TEXT NOT NULL);
+CREATE TABLE links (hash TEXT PRIMARY KEY, person INTEGER NOT NULL REFERENCES people, expires REAL NOT NULL);
+CREATE TABLE wrong_links (address TEXT NOT NULL, at REAL NOT NULL);
 """
 # Passwords only for practice.
```

[`app/reset.py`](../../../practice/m09/password-reset-service/answer/app/reset.py)

```diff
@@ -1,3 +1,9 @@
-"""The password reset. Its parts are missing on purpose: write them."""
+"""The password reset: a link that lasts little, works once and never reaches the database.
+
+A new request does not cancel the links that were already sent. Otherwise anyone who knows a name could cancel
+the link of its owner again and again.
+"""
+import hashlib
+import secrets
 import sqlite3
 
@@ -5,7 +11,12 @@
 from pydantic import BaseModel, Field
 
-from app import database
+from app import database, passwords
 from app.database import Database
 from app.outbox import Outbox
+
+LASTS = 30 * 60
+# The links that still work are the ones that count. So who receives no new link always has one that works.
+MOST_LINKS = 3
+MOST_WRONG, WINDOW = 10, 15 * 60
 
 router = APIRouter()
@@ -17,11 +28,41 @@
 
 
+class Link(BaseModel):
+    token: str = Field(max_length=100)
+
+
+class NewPassword(Link):
+    password: str = Field(min_length=passwords.SHORTEST, max_length=200)
+
+
+def hashed(token: str) -> str:
+    # The token has 256 random bits, so a fast hash is enough. A password needs a slow one.
+    return hashlib.sha256(token.encode()).hexdigest()
+
+
 def ask(db: sqlite3.Connection, name: str) -> None:
-    """Write down that somebody asked for a link. Every name causes the same work."""
-    raise HTTPException(501, "Not written yet")
+    """Write down that somebody asked for a link. It does not look for the name, so every name causes the same work."""
+    db.execute("INSERT INTO asked (name) VALUES (?)", (name,))
+    db.commit()
 
 
 def deliver(db: sqlite3.Connection, outbox: Outbox, now: float) -> None:
     """Send the links that were asked for. It runs after the answer, so nobody can measure it."""
+    asked = [row["name"] for row in db.execute("DELETE FROM asked RETURNING name").fetchall()]
+    db.execute("DELETE FROM links WHERE expires <= ?", (now,))
+    messages = []
+    for name in asked:
+        person = db.execute("SELECT id FROM people WHERE name = ?", (name,)).fetchone()
+        if person is None:
+            continue
+        if db.execute("SELECT COUNT(*) FROM links WHERE person = ?", (person["id"],)).fetchone()[0] >= MOST_LINKS:
+            continue
+        token = secrets.token_urlsafe(32)
+        db.execute("INSERT INTO links (hash, person, expires) VALUES (?, ?, ?)", (hashed(token), person["id"], now + LASTS))
+        messages.append((name, token))
+    # First saved, then sent: a link that arrives always works.
+    db.commit()
+    for name, token in messages:
+        outbox.send_link(name, token)
 
 
@@ -35,4 +76,22 @@
 
 
+def person_of(request: Request, db: sqlite3.Connection, token: str) -> sqlite3.Row:
+    """The person and the end of this link. A wrong one is counted for the address that sent it, and never for a person."""
+    now, address = request.app.state.clock(), request.client.host if request.client else ""
+    db.execute("DELETE FROM wrong_links WHERE at <= ?", (now - WINDOW,))
+    wrong, first = db.execute("SELECT COUNT(*), MIN(at) FROM wrong_links WHERE address = ?", (address,)).fetchone()
+    if wrong >= MOST_WRONG:
+        raise HTTPException(429, "Too many wrong links. Wait and try again", {"Retry-After": str(int(first + WINDOW - now) + 1)})
+    found: sqlite3.Row | None = db.execute(
+        "SELECT people.id, name, expires FROM links JOIN people ON person = people.id WHERE hash = ? AND expires > ?",
+        (hashed(token), now)).fetchone()
+    if found is None:
+        db.execute("INSERT INTO wrong_links (address, at) VALUES (?, ?)", (address, now))
+        db.commit()
+        raise HTTPException(400, "Unknown or expired link")
+    db.rollback()
+    return found
+
+
 @router.post("/reset/request", status_code=202)
 def request_link(request: Request, db: Database, body: Name, later: BackgroundTasks) -> dict[str, str]:
@@ -42,3 +101,21 @@
 
 
-# Missing: POST /reset/confirm and POST /reset/password.
+@router.post("/reset/confirm")
+def confirm(request: Request, db: Database, body: Link) -> dict[str, int]:
+    """For the page, before it shows the form. The link still works after this."""
+    return {"seconds": int(person_of(request, db, body.token)["expires"] - request.app.state.clock())}
+
+
+@router.post("/reset/password", status_code=204)
+def change_password(request: Request, db: Database, body: NewPassword) -> None:
+    person = person_of(request, db, body.token)
+    # The slow part comes before the first change, so the database is not locked while it runs.
+    password = passwords.make(body.password, request.app.state.cost)
+    # Deleting and asking in one command: two requests with the same link cannot both pass.
+    if db.execute("DELETE FROM links WHERE hash = ?", (hashed(body.token),)).rowcount != 1:
+        raise HTTPException(400, "Unknown or expired link")
+    db.execute("DELETE FROM links WHERE person = ?", (person["id"],))
+    db.execute("DELETE FROM sessions WHERE person = ?", (person["id"],))
+    db.execute("UPDATE people SET password = ? WHERE id = ?", (password, person["id"]))
+    db.commit()
+    request.app.state.outbox.send_warning(person["name"])
```

## Verificación

Ejecutamos la solución en Linux. Los dos nombres reciben lo mismo, y sale solo un mensaje:

```text
POST /reset/request {"name":"ines"}      202 {"message":"If this name exists, a link is on its way"}
POST /reset/request {"name":"nobody"}    202 {"message":"If this name exists, a link is on its way"}
outbox: {"to": "ines", "kind": "reset", "link": "http://127.0.0.1:8010/reset#SQ6k_brPZ_..."}
```

Después el enlace, en este orden: una mirada, una contraseña corta, una buena y la misma petición otra vez:

```text
POST /reset/confirm     200 {"seconds":1799}
POST /reset/password    422
POST /reset/password    204
POST /reset/password    400 {"detail":"Unknown or expired link"}
outbox: {"to": "ines", "kind": "changed"}
```

El verificador encuentra 18 problemas en el inicio, porque nada está escrito, y ninguno en la solución. Vale la pena probar una idea equivocada: que cada enlace nuevo cancele el anterior, como hace el portal. El verificador responde con dos pruebas, y una de ellas es `test_who_asks_in_the_name_of_someone_does_not_lock_the_owner_out`.

## Decisiones

**Contar los enlaces que funcionan, y no los mensajes.** Un límite como "tres mensajes por hora" con enlaces de 30 minutos tiene un hueco: un extraño gasta los tres al comienzo, se vencen, y el dueño espera media hora. Aquí un enlace cuenta mientras funciona. Cuando no se envía nada más, hay tres enlaces buenos en el buzón. Los dos números no pueden contradecirse, porque son las mismas filas.

**Un enlace nuevo no cancela los anteriores.** El portal los cancela, en [Recuperación segura de contraseña](../../../modules/m03/safe-password-reset/README.es.md), y allí es una buena elección: quedan menos códigos abiertos. Aquí hay extraños que piden en nombre de otros, y cada solicitud mataría el enlace en el que el dueño está por hacer clic. El precio son hasta tres enlaces abiertos, cada uno con 256 bits aleatorios.

**Una cola, y no un trabajo falso.** Otra opción busca a la persona en el momento y, para un nombre desconocido, hace algo que tarda lo mismo. Es difícil mantenerlo igual: el próximo cambio olvida uno de los lados. Con la cola, la ruta no sabe si el nombre existe, así que no puede contarlo.

**El hash primero, el enlace después.** El hash de la contraseña se hace antes del primer cambio, porque es lento y la base de datos quedaría bloqueada. Después decide el `DELETE`: de dos peticiones simultáneas, solo una encuentra la fila. La otra recibe 400 y no cambia nada. Enviamos dos a la vez 20 veces, y siempre fue un 204 y un 400.

**Los enlaces incorrectos se cuentan por dirección.** Con 256 bits nadie adivina, así que este límite no protege el token. Protege al servicio de trabajo inútil y da una señal a quien observa. Nunca cuenta para una persona, porque entonces un extraño podría cerrar una puerta otra vez.

## Lo que quedó fuera

Una bandeja de salida real puede fallar. Aquí el enlace se guarda primero y se envía después, así que un fallo deja un enlace que nadie recibió, y la persona tiene que pedir otra vez. Una cola real lo intentaría de nuevo. Si el servicio se detiene entre la respuesta y `deliver`, el nombre espera en `asked` hasta la próxima solicitud. El login no tiene límite de intentos, y toda la recuperación es tan segura como el buzón.

## Extensiones

1. La tabla `asked` recibe una fila por cada una, y cada llamada a `deliver` tiene más nombres que buscar. El tamaño de un nombre ya está limitado. Añade un límite por dirección delante de la ruta, igual para todos los nombres, y un límite para el total de la cola. Por encima de él, la respuesta honesta es 503, para todos, y no un 202 silencioso.
2. Deja el segundo factor como está. La recuperación demuestra solo que alguien lee el buzón, y no inicia sesión, así que el próximo login pide el segundo factor como siempre. Si la recuperación lo apagara, el buzón solo abriría la cuenta. Quien perdió el teléfono necesita otro camino, con códigos de recuperación o la secretaría, y un aviso por otro canal.

---

[Guía](../../../docs/localized/README.es.md) · [Volver al proyecto](../README.es.md)

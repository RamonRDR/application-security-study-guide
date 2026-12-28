# Desafíos: respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## 1. El precio en la petición

[`app/main.py`](../../practice/m11/the-price-in-the-request/answer/app/main.py)

```diff
@@ -1,5 +1,5 @@
-"""Quotes of a small shop. This service has a defect on purpose."""
+"""Quotes of a small shop."""
 from fastapi import FastAPI, HTTPException
-from pydantic import BaseModel
+from pydantic import BaseModel, Field
 
 # The prices are in cents.
@@ -8,7 +8,7 @@
 
 class Line(BaseModel):
+    # The page of the shop still sends the price. This model leaves it out, so nothing here can use it.
     code: str
-    quantity: int
-    price: int
+    quantity: int = Field(ge=1, le=100)
 
 
@@ -31,4 +31,4 @@
         if line.code not in CATALOG:
             raise HTTPException(422, "Unknown product")
-        total += line.quantity * line.price
+        total += line.quantity * CATALOG[line.code][1]
     return {"total": total}
```

El servicio le preguntó al visitante un dato que ya tenía. La página mostraba el precio correcto, pero la página corre del lado del visitante, y cualquiera puede enviar otro número. La mejor corrección no compara los dos precios: deja de leer el de la petición, así que ninguna línea futura puede usarlo por error.

La cantidad es diferente, porque solo el visitante la conoce. Ahí el servicio necesita una regla: con una cantidad negativa, una línea pagaba la otra. Para notar este tipo de fallo, toma cada campo de una petición y pregunta quién debería decidirlo.

El verificador no ve el resto del negocio. No sabe si 100 es un buen límite, si dos líneas pueden tener el mismo producto ni qué pasa cuando el catálogo cambia entre el presupuesto y el pedido.

## 2. El login que se va del sitio

[`app/main.py`](../../practice/m11/the-login-that-leaves/answer/app/main.py)

```diff
@@ -1,3 +1,4 @@
-"""The site of a public library: the login and the loans of a reader. This service has a defect on purpose."""
+"""The site of a public library: the login and the loans of a reader."""
+import re
 import secrets
 from typing import Annotated
@@ -10,4 +11,6 @@
 CARDS = {"4417": "Marta", "4418": "Jonas"}
 HOME = "/loans"
+# A path of this site: one slash, then anything except another slash. A browser reads "\" as "/" and ignores tabs.
+OUR_PATH = re.compile(r"/(?![/\\])[^\\\x00-\x20\x7f]*")
 PAGES = Environment(autoescape=True)
 LOGIN = PAGES.from_string("""<!doctype html><title>Rowan Library</title>
@@ -18,4 +21,9 @@
 PAGE = PAGES.from_string("""<!doctype html><title>Rowan Library</title>
 <h1>{{ title }}</h1><p>{{ name }}</p>""")
+
+
+def inside(address: str) -> str:
+    """The address, when it is a path of this site. Anything else becomes the first page of a reader."""
+    return address if OUR_PATH.fullmatch(address) else HOME
 
 
@@ -41,5 +49,5 @@
     def login_page(next: str = HOME, session: Annotated[str, Cookie()] = "") -> Response:
         if session in sessions:
-            return RedirectResponse(next, 303)
+            return RedirectResponse(inside(next), 303)
         return HTMLResponse(LOGIN.render(next=next))
 
@@ -50,5 +58,5 @@
         session = secrets.token_urlsafe(32)
         sessions[session] = card
-        answer = RedirectResponse(next, 303)
+        answer = RedirectResponse(inside(next), 303)
         answer.set_cookie("session", session, httponly=True, samesite="lax")
         return answer
```

Esto es una redirección abierta. El enlace empieza con la dirección verdadera de la biblioteca, así que un lector cuidadoso confía en él, y el propio sitio entrega el lector a otra persona. Lo notas buscando toda respuesta con un `Location` que viene de una petición.

Pedir solo una barra al principio falla, porque `//other-site.example` es la dirección de otro host. Buscar `://` falla en los dos sentidos: deja pasar esa y rechaza una página buena que tiene una dirección en su query. La respuesta describe la forma aceptada: una barra, y después ninguna segunda barra, barra invertida o espacio. La misma función atiende los dos lugares.

El verificador lee la cabecera como lo hace un navegador, pero no es un navegador. Tampoco sabe si alguna ruta de la biblioteca manda al lector afuera por su cuenta.

## 3. El diario que sabe las contraseñas

[`app/diary.py`](../../practice/m11/the-diary-that-knows-passwords/answer/app/diary.py)

```diff
@@ -1,3 +1,3 @@
-"""The diary of the requests: one line of JSON for each one. This file has defects on purpose."""
+"""The diary of the requests: one line of JSON for each one. It chooses facts, and never copies what a visitor sent."""
 import json
 from pathlib import Path
@@ -9,11 +9,12 @@
     line = {
         "method": request.method,
-        "url": str(request.url),
+        # The address as the code has it, "/invitations/{code}": the real one has the code, and maybe a query.
+        "route": getattr(request.scope.get("route"), "path", None),
         "status": status,
         "person": person,
-        "headers": dict(request.headers),
-        "body": body.decode("utf-8", "replace"),
-        "problems": getattr(request.state, "problems", []),
+        "size": len(body),
+        # Only the place of each problem. The error of Pydantic also has the value that was refused.
+        "problems": [".".join(map(str, problem["loc"])) for problem in getattr(request.state, "problems", [])],
     }
     with (folder / "requests.jsonl").open("a", encoding="utf-8") as file:
-        file.write(json.dumps(line, default=str) + "\n")
+        file.write(json.dumps(line) + "\n")
```

El diario copiaba lo que llegaba, así que tenía todo lo que un visitante envía en secreto. Cuatro lugares tenían uno: el cuerpo, la cabecera con el token, la dirección con el código de una invitación, y el error del formulario, porque Pydantic guarda el valor rechazado al lado del motivo. Una lista de nombres para ocultar dejaría pasar los dos últimos, y también el próximo campo.

La respuesta invierte la pregunta. Elige algunos datos que ayudan al soporte y arma la línea con ellos. La ruta es tan útil como la dirección, y no tiene código.

Notas este fallo haciendo una petición de cada tipo y buscando en el archivo lo que escribiste. El verificador hace lo mismo solo con este archivo. No ve el log del servidor web, que suele escribir la dirección entera, ni las líneas de las noches pasadas: esas deben borrarse, y los tokens que tienen deben terminarse.

## 4. La hoja que calcula sola

[`app/sheet.py`](../../practice/m11/the-sheet-that-calculates/answer/app/sheet.py)

```diff
@@ -1,8 +1,20 @@
-"""Writes a CSV file that people open in a spreadsheet. This file has defects on purpose."""
+"""Writes a CSV file that people open in a spreadsheet."""
+import csv
+import io
+
+# A spreadsheet reads a cell that begins with one of these as a formula.
+FORMULA = ("=", "+", "-", "@", "\t", "\r", "\n")
+
+
+def as_text(cell: str | int) -> str | int:
+    """A text never becomes a formula. A number was written by our own code, so "-2" stays a number."""
+    return "'" + cell if isinstance(cell, str) and cell.startswith(FORMULA) else cell
 
 
 def make_sheet(columns: list[str], rows: list[list[str | int]]) -> str:
-    lines = [",".join(columns)]
-    for row in rows:
-        lines.append(",".join(str(cell) for cell in row))
-    return "\r\n".join(lines) + "\r\n"
+    file = io.StringIO(newline="")
+    # The module puts quotes around commas, quotes and line breaks, so a text cannot begin another cell.
+    writer = csv.writer(file)
+    writer.writerow(columns)
+    writer.writerows([as_text(cell) for cell in row] for row in rows)
+    return file.getvalue()
```

Un archivo CSV parece solo datos, pero la hoja de cálculo es un intérprete, y una celda que empieza con un signo igual es un comando. Una fórmula puede hacer más que una suma: puede leer otras celdas y ponerlas en un enlace. El archivo también unía las celdas a mano, así que una coma en una nota bastaba para empezar una celda nueva, y revisar solo el primer carácter no ayudaría.

El módulo `csv` resuelve los límites de las celdas, y una función resuelve el comienzo del texto. Los dos trabajan cuando se escribe el archivo, porque solo el archivo lo lee una hoja de cálculo.

El verificador no abre una hoja de cálculo. [OWASP](https://community.owasp.org/attacks/CSV_Injection) advierte que ninguna forma es segura en todos los programas: el apóstrofo puede desaparecer cuando el archivo se guarda otra vez, algunos idiomas usan punto y coma entre las celdas, y algunos aceptan versiones anchas de los mismos signos.

## 5. Un cupón, dos pedidos

[`app/main.py`](../../practice/m11/one-coupon-two-orders/answer/app/main.py)

```diff
@@ -1,3 +1,3 @@
-"""The orders of a tea shop, with coupons. This service has a defect on purpose."""
+"""The orders of a tea shop, with coupons."""
 import sqlite3
 from collections.abc import Callable, Iterator
@@ -56,5 +56,8 @@
         with database(folder) as db:
             if new.coupon is not None:
-                db.execute("UPDATE coupons SET used = 1 WHERE code = ?", (new.coupon,))
+                # The check above is only a quick answer. This line decides, because the database does it in one step.
+                taken = db.execute("UPDATE coupons SET used = 1 WHERE code = ? AND used = 0", (new.coupon,))
+                if taken.rowcount != 1:
+                    raise HTTPException(409, "This coupon is not valid")
             number = db.execute("INSERT INTO orders (person, coupon, total) VALUES (?, ?, ?)",
                                 (new.person, new.coupon, total)).lastrowid
```

El servicio leía "no usado", esperaba dos segundos y después escribía "usado". En ese tiempo, el dato que había leído dejó de ser verdad. La espera hace fácil ver el problema, pero existe sin ella también. Lo notas buscando una decisión y un cambio en dos pasos.

La respuesta decide dentro del cambio: el `UPDATE` solo toca un cupón que no fue usado, y `rowcount` dice quién llegó primero. El pedido se guarda en la misma transacción, así que un rechazo no guarda nada. La primera comprobación queda solo como una respuesta rápida.

Otras dos correcciones parecen correctas. Marcar el cupón antes de la espera lo pierde cuando el socio está caído. Un bloqueo alrededor de todo hace que la tienda entera espere por un cliente. El verificador ordena dos peticiones en el momento malo exacto, y no demuestra qué pasa con muchos procesos bajo una carga real.

## 6. Medio login

[`app/main.py`](../../practice/m11/half-a-login/answer/app/main.py)

```diff
@@ -1,3 +1,3 @@
-"""The accounts of a savings bank, with a login in two steps. This service has defects on purpose."""
+"""The accounts of a savings bank, with a login in two steps."""
 import hashlib
 import secrets
@@ -27,5 +27,4 @@
 
 class Code(BaseModel):
-    person: str
     code: str
 
@@ -41,15 +40,26 @@
 def create_app(send: Callable[[str, str], None] = print_code) -> FastAPI:
     app = FastAPI()
-    sessions: dict[str, dict[str, str | int | bool]] = {}
-    codes: dict[str, str] = {}
+    # Two places for two different things. A half login is not a session, so no function can take it for one.
+    sessions: dict[str, str] = {}
+    waiting: dict[str, dict[str, str]] = {}
+    tries: dict[str, int] = {}
     emails = {person: person + "@bank.example" for person in PASSWORDS}
 
-    def session_of(authorization: Annotated[str, Header()] = "") -> dict[str, str | int | bool]:
-        session = sessions.get(authorization.removeprefix("Bearer "))
-        if session is None:
+    def token_of(authorization: Annotated[str, Header()] = "") -> str:
+        return authorization.removeprefix("Bearer ")
+
+    Token = Annotated[str, Depends(token_of)]
+
+    def person_of(token: Token) -> str:
+        if token not in sessions:
             raise HTTPException(401, "Log in first")
-        return session
+        return sessions[token]
 
-    Session = Annotated[dict[str, str | int | bool], Depends(session_of)]
+    Person = Annotated[str, Depends(person_of)]
+
+    def start_session(person: str) -> dict[str, str]:
+        token = secrets.token_urlsafe(32)
+        sessions[token] = person
+        return {"token": token, "next": "done"}
 
     @app.post("/login")
@@ -57,38 +67,36 @@
         if not secrets.compare_digest(PASSWORDS.get(form.person, b""), scramble(form.password)):
             raise HTTPException(401, "Wrong name or password")
-        token = secrets.token_urlsafe(32)
-        complete = form.person not in TWO_STEPS
-        sessions[token] = {"person": form.person, "complete": complete, "tries": 0}
-        if not complete:
-            codes[form.person] = f"{secrets.randbelow(10 ** 6):06}"
-            send(form.person, codes[form.person])
-        return {"token": token, "next": "done" if complete else "code"}
+        if form.person not in TWO_STEPS:
+            return start_session(form.person)
+        token, code = secrets.token_urlsafe(32), f"{secrets.randbelow(10 ** 6):06}"
+        waiting[token], tries[token] = {"person": form.person, "code": code}, 0
+        send(form.person, code)
+        return {"token": token, "next": "code"}
 
     @app.post("/login/code")
-    def second_step(form: Code, session: Session, authorization: Annotated[str, Header()] = "") -> dict[str, str]:
-        token = authorization.removeprefix("Bearer ")
-        session["tries"] = int(session["tries"]) + 1
-        if not secrets.compare_digest(codes.get(form.person, "").encode(), form.code.encode()) or not form.code:
-            if session["tries"] == TRIES:
-                del sessions[token]
+    def second_step(form: Code, token: Token) -> dict[str, str]:
+        if token not in waiting:
+            raise HTTPException(401, "Log in first")
+        # The person and the code come from the first step, and never from this request.
+        half = waiting[token]
+        tries[token] += 1
+        right = secrets.compare_digest(half["code"].encode(), form.code.encode())
+        if right or tries[token] == TRIES:
+            del waiting[token], tries[token]
+        if not right:
             raise HTTPException(401, "Wrong code")
-        del codes[form.person]
-        session["complete"] = True
-        return {"token": token, "next": "done"}
+        return start_session(half["person"])
 
     @app.get("/account")
-    def account(session: Session) -> dict[str, str | int]:
-        if not session["complete"]:
-            raise HTTPException(401, "Type the code first")
-        person = str(session["person"])
+    def account(person: Person) -> dict[str, str | int]:
         return {"person": person, "email": emails[person], "balance": 125000}
 
     @app.get("/movements")
-    def movements(session: Session) -> list[dict[str, str | int]]:
-        return [{"person": str(session["person"]), "text": "Salary", "amount": 210000}]
+    def movements(person: Person) -> list[dict[str, str | int]]:
+        return [{"person": person, "text": "Salary", "amount": 210000}]
 
     @app.post("/email")
-    def change_email(form: Email, session: Session) -> dict[str, str]:
-        emails[str(session["person"])] = form.email
+    def change_email(form: Email, person: Person) -> dict[str, str]:
+        emails[person] = form.email
         return {"email": form.email}
 
```

La primera etapa creaba una sesión con una marca, "no completa", y cada función debía recordar mirarla. Una de tres lo hacía. La segunda etapa también leía el nombre de la petición, así que alguien con la contraseña de una persona podía terminar el login con el código de otra cuenta.

Añadir las comprobaciones que faltan pasa la mayoría de las pruebas, y la próxima función va a olvidarse otra vez. La respuesta elimina la media sesión: un login que espera un código vive en otro lugar, y la función que encuentra a la persona no puede verlo. El nombre y el código vienen de ahí, y el token nuevo solo aparece al final.

Notas este fallo usando el token de la primera etapa en todas las direcciones, no solo en la primera página. El verificador no mide el tiempo: aquí un login espera su código para siempre, y un servicio real le da unos minutos y también cuenta las contraseñas equivocadas.

## 7. Una dirección que cualquiera escribe

[`app/address.py`](../../practice/m11/an-address-anyone-can-write/answer/app/address.py)

```diff
@@ -1,8 +1,17 @@
-"""Finds the address of the visitor. This file has a defect on purpose."""
+"""Finds the address of the visitor."""
+from ipaddress import ip_address
 
 
 def visitor(peer: str, forwarded: list[str], proxies: frozenset[str]) -> str:
     """`peer` opened the connection. `forwarded` has the lines of the header X-Forwarded-For. `proxies` are our own machines."""
-    if forwarded:
-        return forwarded[0].split(",")[0].strip()
+    if peer not in proxies:
+        return peer  # Nobody that we know wrote the header.
+    # Each proxy adds at the end the address that it saw. From the right, the first one that is not ours is the visitor.
+    for text in reversed(",".join(forwarded).split(",")):
+        try:
+            address = str(ip_address(text.strip()))
+        except ValueError:
+            return peer
+        if address not in proxies:
+            return address
     return peer
```

El servicio le creía a la primera dirección de la cabecera, que es la parte que escribe el visitante. Cada petición tenía una nueva, y así un límite nuevo. El código funcionaba en todos los casos honestos, porque un visitante honesto no envía la cabecera, y entonces la primera dirección también es la última.

La respuesta pregunta quién escribió cada parte. La conexión no se puede escribir a mano, y cada proxy nuestro añade una dirección al final. Por eso la lectura va desde la derecha, y se detiene en la primera que no es nuestra. [MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Forwarded-For) describe esto y la opción de contar los proxies.

El verificador no ve la producción. Si alguien puede llegar al servicio sin pasar por un proxy, o si la lista de la configuración es vieja, el resultado vuelve a ser incorrecto. Y una dirección no es una persona: una escuela puede compartir una, y un atacante puede tener muchas.

## 8. El boletín de otra persona

[`app/main.py`](../../practice/m11/the-report-of-someone-else/answer/app/main.py)

```diff
@@ -1,3 +1,3 @@
-"""The reports and the calendar of a music school. This service has defects on purpose."""
+"""The reports and the calendar of a music school."""
 import secrets
 import time
@@ -5,5 +5,5 @@
 from typing import Annotated
 
-from fastapi import FastAPI, Header, HTTPException, Request
+from fastapi import FastAPI, Header, HTTPException
 from fastapi.responses import JSONResponse, Response
 from pydantic import BaseModel, Field
@@ -40,31 +40,27 @@
         return person
 
-    @app.middleware("http")
-    async def fast_pages(request: Request, call_next) -> Response:
-        """The same page is not calculated twice."""
-        if request.method != "GET":
-            return await call_next(request)
-        kept = cache.get(request.url.path)
-        if kept is None:
-            answer = await call_next(request)
-            body = b"".join([part async for part in answer.body_iterator])
-            if answer.status_code != 200:
-                return Response(body, answer.status_code, media_type="application/json")
-            cache.put(request.url.path, body)
-            kept = body
-        return Response(kept, media_type="application/json", headers={"Cache-Control": "public, max-age=60"})
-
+    # The cache is used inside each function, after the login, by who knows what the answer depends on.
     @app.get("/calendar")
-    def calendar(month: Annotated[int, Field(ge=1, le=12)] = 1) -> dict[str, int | str]:
-        calculating("calendar")
-        return {"month": month, "concert": f"Day {month + 10}"}
+    def calendar(answer: Response, month: Annotated[int, Field(ge=1, le=12)] = 1) -> dict[str, int | str]:
+        key = ("calendar", month)
+        if cache.get(key) is None:
+            calculating("calendar")
+            cache.put(key, {"month": month, "concert": f"Day {month + 10}"})
+        answer.headers["Cache-Control"] = "public, max-age=60"
+        return cache.get(key)
 
     @app.get("/reports/{term}")
-    def report(term: Annotated[int, Field(ge=1, le=3)], authorization: Annotated[str, Header()] = "") -> dict[str, str | int | list[int]]:
+    def report(answer: Response, term: Annotated[int, Field(ge=1, le=3)],
+               authorization: Annotated[str, Header()] = "") -> dict[str, str | int | list[int]]:
         person = person_of(authorization)
         if person not in STUDENTS:
             raise HTTPException(404, "Only students have a report")
-        calculating("report")
-        return {"student": person, "term": term, "marks": marks[person, term]}
+        key = ("report", person, term)
+        if cache.get(key) is None:
+            calculating("report")
+            cache.put(key, {"student": person, "term": term, "marks": list(marks[person, term])})
+        # No browser and no machine on the way keeps a copy.
+        answer.headers["Cache-Control"] = "no-store"
+        return cache.get(key)
 
     @app.post("/marks", status_code=201)
@@ -75,5 +71,5 @@
             raise HTTPException(422, "Unknown student")
         marks[new.student, new.term].append(new.mark)
-        cache.remove(f"/reports/{new.term}")
+        cache.remove(("report", new.student, new.term))
         return JSONResponse({"student": new.student}, 201)
 
```

La caché respondía antes de comprobar el login, y su clave era solo la ruta. Dos preguntas diferentes, "el boletín de Lucia" y "el boletín de Pavel", tenían el mismo nombre. La cabecera lo empeoraba: `public` permitía que una máquina entre la escuela y los alumnos guardara una página privada. La query también faltaba, así que febrero mostraba enero.

La clave debe tener todo lo que cambia la respuesta, y la comprobación de quién pide debe ir antes de la caché. La respuesta lleva la caché dentro de cada función, porque solo la función sabe de qué depende su resultado. Apagar la caché corrige el fallo y trae de vuelta los dos segundos.

Lo notas pidiendo la misma página como dos personas, una después de la otra, y luego sin login. El verificador no ve una caché fuera del servicio, ni lo que quedó en los navegadores que ya recibieron la página equivocada.

## 9. Una firma, dos sentidos

[`app/signing.py`](../../practice/m11/one-signature-two-meanings/answer/app/signing.py)

```diff
@@ -1,9 +1,12 @@
-"""Signs the values of a link. This file has defects on purpose."""
+"""Signs the values of a link."""
 import hashlib
 import hmac
+import json
 
 
 def sign(key: bytes, kind: str, values: list[str | int]) -> str:
-    text = "".join(str(value) for value in values)
+    # JSON marks where each value begins and ends, and writes a quote inside a value in another way.
+    # So two different lists never give the same text. The kind is signed too: a gift is not an invitation.
+    text = json.dumps([kind, *values])
     return hmac.new(key, text.encode(), hashlib.sha256).hexdigest()
 
```

Un HMAC protege una fila de bytes, y nada más. El servicio unía los campos sin un límite, así que `For seat 9` con 50 y `For seat ` con 950 daban los mismos bytes, y la misma firma correcta. El tipo también quedaba afuera, así que una firma tenía dos lecturas.

Un separador solo mueve el problema, porque el visitante puede escribir el separador. Las comillas escritas a mano fallan igual. El texto necesita una forma en la que dos listas diferentes nunca parezcan iguales. JSON la tiene, ya que cambia las comillas que están dentro de un valor. La longitud antes de cada valor también funciona. Después, el tipo entra como el primer valor.

Lo notas preguntando qué otros valores darían el mismo texto firmado. El verificador prueba muchas marcas, y no todas. Tampoco pide lo que todavía les falta a estos enlaces: una fecha de vencimiento y un solo uso.

## 10. La exportación de ayer

[`app/main.py`](../../practice/m11/the-export-of-yesterday/answer/app/main.py)

```diff
@@ -1,3 +1,3 @@
-"""The projects of a construction company, with exports that are prepared later. This service has defects on purpose."""
+"""The projects of a construction company, with exports that are prepared later."""
 import csv
 import io
@@ -67,7 +67,7 @@
     @app.post("/projects/{project}/exports", status_code=202)
     def ask(project: str, person: Person) -> dict[str, str]:
-        role = role_in(project, person)
+        role_in(project, person)
         number = secrets.token_urlsafe(16)
-        exports[number] = {"project": project, "person": person, "costs": role == "manager", "status": "waiting", "file": ""}
+        exports[number] = {"project": project, "person": person, "costs": False, "status": "waiting", "file": ""}
         return {"id": number}
 
@@ -77,4 +77,10 @@
         for export in list(exports.values()):
             if export["status"] == "waiting":
+                # Time has passed since the request, so the role is the one of this moment.
+                role = members[export["project"]].get(export["person"])
+                if role is None:
+                    export["status"] = "refused"
+                    continue
+                export["costs"] = role == "manager"
                 file = io.StringIO(newline="")
                 writer = csv.writer(file)
@@ -86,17 +92,25 @@
     app.state.prepare = prepare
 
+    def export_of(number: str, person: str) -> dict[str, Any]:
+        """The export, for the person who asked for it and who may still see all that it has."""
+        export = exports.get(number)
+        if export is None or export["person"] != person:
+            raise HTTPException(404, "Unknown export")
+        role = members[export["project"]].get(person)
+        if role is None or export["costs"] and role != "manager":
+            raise HTTPException(404, "Unknown export")
+        return export
+
     @app.get("/exports/{number}")
     def status(number: str, person: Person) -> dict[str, str]:
-        if number not in exports:
-            raise HTTPException(404, "Unknown export")
-        return {"project": exports[number]["project"], "status": exports[number]["status"]}
+        export = export_of(number, person)
+        return {"project": export["project"], "status": export["status"]}
 
     @app.get("/exports/{number}/file")
     def deliver(number: str, person: Person) -> Response:
-        if number not in exports:
-            raise HTTPException(404, "Unknown export")
-        if exports[number]["status"] != "ready":
+        export = export_of(number, person)
+        if export["status"] != "ready":
             raise HTTPException(409, "Not ready")
-        return Response(exports[number]["file"], media_type="text/csv", headers={"Content-Disposition": 'attachment; filename="tasks.csv"'})
+        return Response(export["file"], media_type="text/csv", headers={"Content-Disposition": 'attachment; filename="tasks.csv"'})
 
     return app
```

El permiso se comprobaba en el mostrador y nunca más. El trabajo tenía tres momentos, la solicitud, la preparación y la entrega, y el servicio trataba la respuesta del primero como un hecho que dura. Entre ellos, una persona puede salir o cambiar de rol. El número largo de la exportación parecía una protección, y solo dice que nadie lo adivina: un enlace en un correo viejo todavía lo tiene.

La respuesta pregunta otra vez en cada momento. La preparación usa el rol de ahora, y anota si el archivo tiene costos. La entrega compara ese dato con el rol de ahora, por una función que atiende las dos direcciones.

Lo notas dibujando el tiempo entre la comprobación y el uso. El verificador no puede ver los archivos que ya se descargaron. Tampoco pregunta cuánto tiempo vive un archivo: borrarlo después de un día hace más pequeña toda esta cuestión.

## 11. Pruebas que no notan nada

[`tests/test_access.py`](../../practice/m11/tests-that-notice-nothing/answer/tests/test_access.py)

```diff
@@ -1,27 +1,47 @@
-"""Who may see and change the records of the clinic. All these tests pass, and they notice almost nothing, on purpose."""
+"""Who may see and change the records of the clinic."""
 import pytest
 
-
-def test_a_visitor_without_a_login_sees_nothing(ask):
-    assert ask(None, "GET", "/animal/1").status_code != 200
+STAFF = ["vera", "remo", "inga"]
 
 
-def test_a_client_does_not_see_the_animal_of_another(ask):
+def treatments(ask, number):
+    """What the clinic has now, read by someone who always may."""
+    return ask("vera", "GET", f"/animals/{number}").json()["treatments"]
+
+
+@pytest.mark.parametrize("person", [None, "nobody"])
+@pytest.mark.parametrize("method, path, values", [("GET", "/animals", {}), ("GET", "/animals/1", {}),
+                                                  ("POST", "/animals/1/treatments", {"text": "Bath"})])
+def test_a_visitor_without_a_login_sees_nothing(ask, person, method, path, values):
+    assert ask(person, method, path, **values).status_code == 401
+
+
+def test_a_client_sees_their_animal_and_not_the_one_of_another(ask):
+    assert ask("carl", "GET", "/animals/1").json()["name"] == "Pipa"
     answer = ask("carl", "GET", "/animals/2")
-    if answer.status_code == 404:
-        assert "Bolt" not in answer.text
+    assert answer.status_code == 404
+    assert "Bolt" not in answer.text
 
 
 def test_the_list_of_a_client_has_only_their_animals(ask):
-    names = [animal["name"] for animal in ask("carl", "GET", "/animals").json()]
-    assert "Pipa" in names
+    assert [animal["name"] for animal in ask("carl", "GET", "/animals").json()] == ["Pipa"]
+    assert [animal["name"] for animal in ask("dora", "GET", "/animals").json()] == ["Bolt"]
 
 
-@pytest.mark.parametrize("person", ["remo", "carl"])
-def test_only_a_vet_writes_treatments(ask, person):
-    answer = ask(person, "POST", "/animals/1/treatments", note="Ready to go home")
-    assert answer.status_code >= 400
+@pytest.mark.parametrize("person", STAFF)
+def test_who_works_in_the_clinic_sees_every_animal(ask, person):
+    assert [animal["name"] for animal in ask(person, "GET", "/animals").json()] == ["Pipa", "Bolt"]
+    assert ask(person, "GET", "/animals/2").status_code == 200
+
+
+# Every role except the vet, and not only the first one that we remember. The status and the effect are both checked.
+@pytest.mark.parametrize("person, number, status", [("remo", 1, 403), ("inga", 1, 403), ("carl", 1, 403), ("carl", 2, 404)])
+def test_only_a_vet_writes_treatments(ask, person, number, status):
+    before = treatments(ask, number)
+    assert ask(person, "POST", f"/animals/{number}/treatments", text="Ready to go home").status_code == status
+    assert treatments(ask, number) == before
 
 
 def test_the_vet_writes_a_treatment(ask):
-    assert ask("vera", "POST", "/animals/1/treatments", text="Bath")
+    assert ask("vera", "POST", "/animals/1/treatments", text="Bath").status_code == 201
+    assert treatments(ask, 1) == ["Vaccine", "Bath"]
```

Cada prueba vieja tenía un buen nombre y una forma de pasar sin demostrarlo. Una usaba `/animal/1`, una dirección que no existe, y aceptaba cualquier cosa excepto 200. Una tenía su comprobación dentro de un `if`. Una preguntaba si el animal correcto estaba en la lista, y no si el equivocado estaba fuera. Una enviaba el campo `note`, así que el rechazo era sobre el formulario y no sobre el rol. La última nunca miraba la respuesta.

La reparación dice el estado exacto, mira el efecto como otra persona, y prueba todos los roles, porque una regla como "la recepción no" deja entrar a la pasante. También demuestra que la veterinaria todavía puede escribir.

La forma de confiar en una prueba es romper el código y verla fallar. El verificador lo hace con solo seis errores. Una herramienta de pruebas de mutación lo hace con muchos más, y aun así no conoce una regla que nadie escribió.

## 12. Muchas puertas, una llave

[`rule.py`](../../practice/m11/many-doors-one-key/answer/rule.py)

```diff
@@ -1,3 +1,3 @@
-"""Finds one password tried against many names, in the log of a login. This file has parts missing on purpose.
+"""Finds one password tried against many names, in the log of a login.
 
     python rule.py office.jsonl attack.jsonl
@@ -8,4 +8,5 @@
 import sys
 from collections import defaultdict
+from datetime import datetime
 from pathlib import Path
 
@@ -15,12 +16,44 @@
 
 
+def moment(event: dict) -> float:
+    return datetime.fromisoformat(event["at"]).timestamp()
+
+
+def without_success(events: list[dict]) -> list[dict]:
+    """The refusals of people who did not enter from this address soon after. The others were typing mistakes."""
+    entered = defaultdict(list)
+    for event in events:
+        if event["event"] == "accepted":
+            entered[event["who"]].append(moment(event))
+    return [event for event in events if event["event"] == "refused"
+            and not any(0 <= time - moment(event) <= MISTAKE for time in entered[event["who"]])]
+
+
+def busiest(refusals: list[dict]) -> tuple[set[str | None], float]:
+    """The largest group of names in any window of 30 minutes, and when that window begins."""
+    best: tuple[set[str | None], float] = (set(), 0)
+    for first in refusals:
+        start = moment(first)
+        names = {event["who"] for event in refusals if 0 <= moment(event) - start <= WINDOW}
+        if len(names) > len(best[0]):
+            best = names, start
+    return best
+
+
 def find(events: list[dict]) -> list[dict]:
     """One alert for each address: {"address": ..., "names": [...], "entered": [...]}."""
-    refused = defaultdict(set)
-    for event in events:
-        if event["event"] == "refused":
-            refused[event["from"]].add(str(event["who"]))
-    return [{"address": address, "names": sorted(names), "entered": []}
-            for address, names in sorted(refused.items()) if len(names) >= NAMES]
+    by_address = defaultdict(list)
+    for event in sorted(events, key=moment):
+        by_address[event["from"]].append(event)
+    alerts = []
+    for address, group in sorted(by_address.items()):
+        names, start = busiest(without_success(group))
+        if len(names) < NAMES:
+            continue
+        accepted = [event for event in group if event["event"] == "accepted"]
+        before = {event["who"] for event in accepted if moment(event) < start}
+        entered = {event["who"] for event in accepted if moment(event) >= start} - before
+        alerts.append({"address": address, "names": sorted(name for name in names if name is not None), "entered": sorted(entered)})
+    return alerts
 
 
```

La regla vieja contaba nombres rechazados, y una oficina llena tiene muchos. Lo que separa las dos historias es el final: una persona honesta escribe otra vez y entra, y el atacante va al siguiente nombre. Así que la regla quita los rechazos con final feliz, y solo después cuenta.

El tiempo también importa. Las medias horas fijas cortan un ataque lento en dos, y una regla sin tiempo suma los errores de una semana entera. `entered` es la parte más útil de la alerta, porque dice qué cuenta mirar primero.

Una regla así se juzga con dos archivos, uno que debe sonar y uno que no. El verificador no ve un ataque que usa muchas direcciones, ni uno más lento que tu período. Los dos necesitan otra historia, como los rechazos de todo el servicio comparados con un día normal. La respuesta también compara todos los rechazos de una dirección entre sí, lo que es lento para un log muy grande.

---

[Guía](../../docs/localized/README.es.md) · [Volver a los enunciados](../../challenges/README.es.md)

# Envío de documentos: solución

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Archivos

[`app/documents.py`](../../../practice/m09/document-upload/answer/app/documents.py)

```diff
@@ -1,4 +1,6 @@
-"""Receive, list, deliver and delete documents. This file has defects on purpose."""
-import mimetypes
+"""Receive, list, deliver and delete documents."""
+import secrets
+import sqlite3
+from pathlib import Path
 from typing import Annotated
 
@@ -10,21 +12,63 @@
 
 router = APIRouter()
+# The first bytes of each kind that the accountant needs, its type and the ends that its name may have.
+KINDS = [
+    (b"%PDF-", "application/pdf", (".pdf",)),
+    (b"\x89PNG\r\n\x1a\n", "image/png", (".png",)),
+    (b"\xff\xd8\xff", "image/jpeg", (".jpg", ".jpeg")),
+]
+
+
+def kind_of(beginning: bytes, name: str) -> str:
+    """The content decides, and the name has to agree, because it chooses the program that opens the file."""
+    for first, kind, ends in KINDS:
+        if beginning.startswith(first) and name.lower().endswith(ends):
+            return kind
+    raise HTTPException(415, "Send a PDF, PNG or JPEG document, with a name that says so")
+
+
+def check_quota(request: Request, db: sqlite3.Connection, person: str, size: int) -> None:
+    number, used = db.execute("SELECT COUNT(*), COALESCE(SUM(size), 0) FROM documents WHERE person = ?", (person,)).fetchone()
+    if number >= request.app.state.most or used + size > request.app.state.space:
+        raise HTTPException(409, "There is no space left. Delete a document first")
+
+
+async def write(request: Request, path: Path, name: str) -> tuple[str, int]:
+    """Write each piece as it arrives, and stop at the first one that is too much. Return the type and the size."""
+    size, beginning = 0, b""
+    with path.open("xb") as file:
+        async for piece in request.stream():
+            size += len(piece)
+            if size > request.app.state.largest:
+                raise HTTPException(413, "The document is too large")
+            beginning = (beginning + piece[:8])[:8]
+            file.write(piece)
+    return kind_of(beginning, name), size
 
 
 @router.post("/documents", status_code=201)
-async def receive(request: Request, db: Database, person: Person, name: Annotated[str, Query(max_length=100)]) -> dict[str, int]:
+async def receive(request: Request, db: Database, person: Person,
+                  name: Annotated[str, Query(min_length=1, max_length=100)]) -> dict[str, int]:
     """The body of the request is the document, and its name comes in the address."""
-    stored = (request.app.state.folder / "files" / name).resolve()
-    if not stored.is_relative_to(request.app.state.folder.resolve()):
-        # This is not the fix. It is a limit of the exercise, so that a try never touches a file of yours.
-        raise HTTPException(400, "The exercise never writes outside its folder of data")
-    content = await request.body()
-    stored.write_bytes(content)
-    if len(content) > request.app.state.largest:
-        raise HTTPException(413, "The document is too large")
-    kind = mimetypes.MimeTypes().guess_type(name)[0] or "application/octet-stream"
-    row = db.execute("INSERT INTO documents (person, name, type, size, stored) VALUES (?, ?, ?, ?, ?) RETURNING id",
-                     (person, name, kind, len(content), str(stored))).fetchone()
-    db.commit()
+    if not name.isprintable():
+        raise HTTPException(422, "The name has characters that nobody can see")
+    # Whoever is already full does not send a megabyte to discover it.
+    check_quota(request, db, person, 0)
+    # The name of the visitor is only a text of the table. The disk receives a name of ours.
+    stored = secrets.token_hex(16)
+    path = request.app.state.folder / "files" / stored
+    try:
+        kind, size = await write(request, path, name)
+        # The quota again, now with the size, and in the same transaction as the new line: another upload of the
+        # same person may have ended while this one was arriving.
+        db.execute("BEGIN IMMEDIATE")
+        check_quota(request, db, person, size)
+        row = db.execute("INSERT INTO documents (person, name, type, size, stored) VALUES (?, ?, ?, ?, ?) RETURNING id",
+                         (person, name, kind, size, stored)).fetchone()
+        db.commit()
+    except BaseException:
+        # Also when the visitor goes away in the middle. Without a line in the table, nobody would find this file.
+        path.unlink(missing_ok=True)
+        raise
     return {"id": row["id"]}
 
@@ -36,15 +80,18 @@
 
 @router.get("/documents/{document_id}")
-def deliver(db: Database, person: Person, document_id: int) -> Response:
+def deliver(request: Request, db: Database, person: Person, document_id: int) -> Response:
     row = db.execute("SELECT * FROM documents WHERE id = ? AND person = ?", (document_id, person)).fetchone()
     if row is None:
         raise HTTPException(404, "No such document")
-    return FileResponse(row["stored"], media_type=row["type"])
+    # With a filename, the answer is an attachment. FileResponse encodes the name, so it cannot write another header.
+    return FileResponse(request.app.state.folder / "files" / row["stored"], media_type=row["type"], filename=row["name"],
+                        headers={"X-Content-Type-Options": "nosniff"})
 
 
 @router.delete("/documents/{document_id}", status_code=204)
-def delete(db: Database, person: Person, document_id: int) -> None:
-    done = db.execute("DELETE FROM documents WHERE id = ? AND person = ?", (document_id, person))
-    if done.rowcount == 0:
+def delete(request: Request, db: Database, person: Person, document_id: int) -> None:
+    row = db.execute("DELETE FROM documents WHERE id = ? AND person = ? RETURNING stored", (document_id, person)).fetchone()
+    if row is None:
         raise HTTPException(404, "No such document")
     db.commit()
+    (request.app.state.folder / "files" / row["stored"]).unlink(missing_ok=True)
```

## Verificación

Lo ejecutamos en Linux y enviamos los mismos tres documentos a las dos versiones: una página, un PDF llamado `../moved.pdf` y tres millones de bytes. Esto es lo que tenía la carpeta después:

```text
before   page.html 201, ../moved.pdf 201, big.pdf 413
         data/documents.db         8192
         data/files/page.html      17
         data/files/big.pdf        3000000
         data/moved.pdf            17

after    page.html 415, ../moved.pdf 201, big.pdf 413
         data/documents.db         8192
         data/files/ee38432491e07b90888bfa436775b717    17
```

En la primera versión, el PDF salió de su carpeta, y el documento rechazado quedó en el disco, completo. Los encabezados de una entrega también cambiaron:

```text
before   content-type: text/html; charset=utf-8

after    content-type: application/pdf
         content-disposition: attachment; filename="../moved.pdf"
         x-content-type-options: nosniff
```

El verificador encuentra 12 problemas en el inicio y ninguno en la solución.

## Decisiones

**El disco nunca conoce el nombre.** `write` recibe una ruta que hicimos nosotros. No hay nada que limpiar, así que no hay nada que olvidar: ni `..`, ni ruta completa, ni nombre especial de Windows, ni dos documentos en el mismo lugar. El nombre vuelve al visitante por `FileResponse`, que lo codifica. Un navegador no sigue las carpetas en un nombre como `../moved.pdf`: la [RFC 6266](https://datatracker.ietf.org/doc/html/rfc6266#section-4.3) le dice que no confíe en ellas.

**La cuota se pregunta dos veces.** La primera es una cortesía: quien está lleno no envía un megabyte para nada. La segunda decide, dentro de la transacción que escribe la línea. Entre las dos puede haber llegado otro documento, y así el verificador supera el límite de una versión que pregunta una sola vez.

**La transacción empieza tarde.** Abrirla antes del envío también haría correcta la cuenta, y un cliente con un teléfono lento bloquearía la base de datos para todos. Por eso `BEGIN IMMEDIATE` llega cuando todos los bytes ya están aquí.

**Un `except BaseException`.** Un linter se queja de él, con razón en la mayor parte del código. Aquí el archivo tiene que irse en cualquier salida: un rechazo, un visitante que se fue, un servidor que se está deteniendo. Limpia y vuelve a lanzar, así que nada queda oculto.

**Rechazado: confiar en `Content-Length`.** Sirve para rechazar pronto, pero lo escribe el visitante, y un documento enviado en trozos no lo tiene. El conteo es el único límite con el que no se discute.

## Lo que quedó fuera

Un PDF que empieza bien puede atacar un lector antiguo, y nadie lo examina aquí. La escritura de un trozo detiene las otras peticiones por un instante, porque la ruta es `async` y el disco no lo es. Con 400 clientes esto es poco, y un servicio grande entrega la escritura a otros hilos. Los documentos no están cifrados en el disco y no tienen fecha de salida, lo que importa en papeles con datos personales.

## Extensiones

1. Un archivo sin línea en la tabla. Nadie puede leerlo, y ocupa un espacio que ninguna cuota cuenta. Una pequeña tarea compara la carpeta con la columna `stored` y borra los archivos sin línea que tienen más de un día. La edad importa, porque un archivo sin línea también puede ser un envío que está llegando ahora. El otro orden, primero la línea y después el archivo, dejaría en la lista un documento que no se abre.
2. Ninguno. El tamaño es pequeño y el número es correcto. Lo que falta es un límite de tiempo: un máximo para el envío completo y para el silencio entre dos trozos. El servidor que está delante de la aplicación suele tener los dos. Un máximo de envíos simultáneos por persona también ayuda.
3. Solo para `image/png` e `image/jpeg`, otra ruta o un parámetro responde con `inline`, y `nosniff` se queda. El tipo viene de nuestra lista corta, así que el navegador nunca ve una página. Un PDF sigue como adjunto. Un paso más fuerte es crear una copia más pequeña de la foto, que también quita el lugar donde se tomó, y mostrar solo la copia.

---

[Guía](../../../docs/localized/README.es.md) · [Volver al proyecto](../README.es.md)

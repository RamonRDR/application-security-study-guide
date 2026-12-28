# Envio de documentos: solução

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Arquivos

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

## Verificação

Executamos no Linux e enviamos os mesmos três documentos às duas versões: uma página, um PDF chamado `../moved.pdf` e três milhões de bytes. Isto é o que a pasta tinha depois:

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

Na primeira versão, o PDF saiu da pasta dele, e o documento recusado ficou no disco, inteiro. Os cabeçalhos de uma entrega também mudaram:

```text
before   content-type: text/html; charset=utf-8

after    content-type: application/pdf
         content-disposition: attachment; filename="../moved.pdf"
         x-content-type-options: nosniff
```

O verificador encontra 12 problemas no início e nenhum na solução.

## Decisões

**O disco nunca fica sabendo do nome.** `write` recebe um caminho que nós fizemos. Não há nada para limpar, então não há nada para esquecer: nem `..`, nem caminho completo, nem nome especial do Windows, nem dois documentos no mesmo lugar. O nome volta ao visitante por `FileResponse`, que o codifica. Um navegador não segue as pastas em um nome como `../moved.pdf`: a [RFC 6266](https://datatracker.ietf.org/doc/html/rfc6266#section-4.3) diz para não confiar nelas.

**A cota é perguntada duas vezes.** A primeira é uma gentileza: quem está cheio não envia um megabyte à toa. A segunda decide, dentro da transação que escreve a linha. Entre as duas, outro documento pode ter chegado, e é assim que o verificador passa do limite de uma versão que pergunta só uma vez.

**A transação começa tarde.** Abri-la antes do envio também deixaria a conta certa, e um cliente com um celular lento travaria o banco para todos. Por isso `BEGIN IMMEDIATE` vem quando todos os bytes já estão aqui.

**Um `except BaseException`.** Um linter reclama dele, com razão na maior parte do código. Aqui o arquivo precisa sair em qualquer saída: uma recusa, um visitante que foi embora, um servidor que está parando. Ele limpa e lança de novo, então nada fica escondido.

**Rejeitado: confiar em `Content-Length`.** Ele serve para recusar cedo, mas o visitante o escreve, e um documento enviado em pedaços não o tem. A contagem é o único limite com que não se discute.

## O que ficou de fora

Um PDF que começa certo pode atacar um leitor antigo, e ninguém o examina aqui. A escrita de um pedaço para as outras requisições por um instante, porque a rota é `async` e o disco não é. Com 400 clientes isso é pouco, e um serviço grande entrega a escrita a outras threads. Os documentos não estão criptografados no disco e não têm data para sair, o que importa para papéis com dados pessoais.

## Extensões

1. Um arquivo sem linha na tabela. Ninguém consegue lê-lo, e ele ocupa um espaço que nenhuma cota conta. Uma pequena tarefa compara a pasta com a coluna `stored` e apaga os arquivos sem linha com mais de um dia. A idade importa, porque um arquivo sem linha também pode ser um envio que está chegando agora. A outra ordem, primeiro a linha e depois o arquivo, deixaria na lista um documento que não abre.
2. Nenhum deles. O tamanho é pequeno e o número está certo. O que falta é um limite de tempo: um máximo para o envio inteiro e para o silêncio entre dois pedaços. O servidor na frente da aplicação costuma ter os dois. Um máximo de envios simultâneos por pessoa também ajuda.
3. Só para `image/png` e `image/jpeg`, outra rota ou um parâmetro responde com `inline`, e `nosniff` fica. O tipo vem da nossa lista curta, então o navegador nunca vê uma página. Um PDF continua como anexo. Um passo mais forte é criar uma cópia menor da foto, que também remove o lugar onde ela foi tirada, e mostrar só a cópia.

---

[Guia](../../../docs/localized/README.pt-BR.md) · [Voltar para o projeto](../README.pt-BR.md)

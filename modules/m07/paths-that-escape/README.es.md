# Rutas que escapan

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Demostrar una ruta que sale de la carpeta y mantener cada archivo dentro de ella

## Prerrequisitos

[Recibir archivos](../receiving-files/README.es.md), con los dos documentos que enviaste. Opcional: [pathlib](https://github.com/RamonRDR/python-study-guide/blob/v2.1.0/standard-library/01-pathlib/README.es.md) en la guía de Python.

## Conceptos

`read_document` une la carpeta del pedido y el nombre que vino en la dirección. Dos puntos seguidos significan "la carpeta de arriba", así que `../../stockgate.db` sale de los documentos y llega a la base de datos, con los datos de todas las empresas. Una ruta completa es peor: en Python, unir una carpeta y `/etc/hostname` [descarta la carpeta](https://docs.python.org/3/library/pathlib.html#operators).

Las primeras correcciones que la gente escribe miran el texto:

- **Quitar los dos puntos.** La ruta completa no tiene ninguno, y aun así sale.
- **Comprobar que la ruta empieza con la carpeta.** `documents/1/../../stockgate.db` empieza con ella.

Lo que funciona es preguntar dónde termina la ruta de verdad: `resolve()` sigue los puntos y los enlaces, y después `is_relative_to()` dice si el resultado está dentro. Los dos son necesarios, en este orden.

Hay una idea más fuerte: el texto del visitante nunca se convierte en una ruta. El portal da a cada archivo un nombre aleatorio. Una tabla guarda el nombre que la gente ve, y un nombre que no existe en ella es solo un 404. Los nombres que un sistema trata de forma especial, como `NUL` en Windows, también dejan de importar. El costo es una tabla más, y los documentos viejos tienen que mudarse.

## Ejemplos

La demostración, en `tests/test_security.py`:

```python
def test_a_name_is_never_a_path(portal, log_in):
    ana, folder = log_in("ana"), portal.state.folder
    send(ana, "../../invoice.pdf")
    for name in ("../../stockgate.db", "..\\..\\stockgate.db", str(folder / "stockgate.db")):
        assert ana.get("/orders/1/document", params={"name": name}).status_code == 404
    assert ana.get("/orders/1/document", params={"name": "invoice.pdf"}).content == PDF
```

Primero, la corrección pequeña. En `read_document`, reemplaza el comentario del fallo, la línea `path =` y la comprobación del archivo:

```python
    folder = (request.app.state.folder / "documents" / str(order_id)).resolve()
    path = (folder / name).resolve()
    if not path.is_relative_to(folder) or not path.is_file():
        raise HTTPException(404, "No such document")
```

Ejecuta las pruebas: el fallo está cerrado. Recuerda estas líneas para programas que deben usar una ruta de fuera. Ahora la más fuerte. En `app/documents.py`, agrega `import secrets` e `import sqlite3`, y pon estas cuatro funciones en el lugar de `save`:

```python
def save(db: sqlite3.Connection, folder: Path, order_id: int, filename: str, content: bytes) -> None:
    name = shown_name(filename)
    if len(content) > LARGEST:
        raise HTTPException(413, "The document is larger than 5 MB")
    kind = kind_of(content, name)
    if kind is None:
        raise HTTPException(415, "Send a PDF, PNG or JPEG file, with the right end in its name")
    found = [row["name"] for row in db.execute("SELECT name FROM documents WHERE order_id = ?", (order_id,))]
    if len(found) >= MOST:
        raise HTTPException(409, f"This order already has {MOST} documents")
    if name in found:
        raise HTTPException(409, "This order already has a document with this name")
    keep(db, folder, order_id, name, kind, content)


def keep(db: sqlite3.Connection, folder: Path, order_id: int, name: str, kind: str, content: bytes) -> None:
    identifier = secrets.token_hex(16)
    db.execute("INSERT INTO documents (id, order_id, name, kind) VALUES (?, ?, ?, ?)",
               (identifier, order_id, name, kind))
    (folder / "documents" / identifier).write_bytes(content)


def find(db: sqlite3.Connection, folder: Path, order_id: int, name: str) -> tuple[Path, str]:
    """Return the file and its kind. The name of the visitor is compared in the table, and never becomes a path."""
    row = db.execute("SELECT id, kind FROM documents WHERE order_id = ? AND name = ?", (order_id, name)).fetchone()
    if row is None:
        raise HTTPException(404, "No such document")
    return folder / "documents" / row["id"], row["kind"]


def move_old(db: sqlite3.Connection, folder: Path) -> list[Path]:
    """Copy the documents of an earlier stage, which are in one folder for each order. Return the old files."""
    old = [path for path in (folder / "documents").glob("*/*") if path.parent.name.isdecimal() and path.is_file()]
    for path in old:
        content = path.read_bytes()
        keep(db, folder, int(path.parent.name), path.name, kind_of(content, path.name) or UNKNOWN, content)
    return old
```

En `app/orders.py`, cambia las dos funciones y quita `HTTPException` del import:

```python
@router.post("/orders/{order_id}/documents")
def add_document(request: Request, db: Database, mine: MyOrders, order_id: OrderId, document: UploadFile) -> Response:
    mine.find(order_id)
    # One byte more than the limit is enough to know that it is too large.
    content = document.file.read(documents.LARGEST + 1)
    documents.save(db, request.app.state.folder, order_id, document.filename or "", content)
    return go_to(f"/orders/{order_id}")


@router.get("/orders/{order_id}/document")
def read_document(request: Request, db: Database, mine: MyOrders, order_id: OrderId, name: str) -> Response:
    mine.find(order_id)
    path, kind = documents.find(db, request.app.state.folder, order_id, name)
    # `filename` makes it an attachment: the browser saves the file, and never opens it as a page of the portal.
    return FileResponse(path, media_type=kind, filename=name)
```

Al final de `order_page`, los nombres vienen de la tabla. Estas líneas reemplazan las de `folder`, `documents` y `return`:

```python
    names = [row["name"] for row in db.execute("SELECT name FROM documents WHERE order_id = ? ORDER BY name", (order_id,))]
    return pages.TemplateResponse(request, "order.html", {
        "person": person, "order": order, "comments": comments, "documents": names})
```

En `app/database.py`, cambia el import a `from app import clock, documents`, pon esto debajo de `TABLES` y cambia `FORMAT` a 6:

```python
DOCUMENTS = """CREATE TABLE documents (id TEXT PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders,
                        name TEXT NOT NULL, kind TEXT NOT NULL, UNIQUE (order_id, name));"""
```

La función `upgrade` tiene un comienzo nuevo, una etapa nueva antes de `if version != FORMAT` y un final nuevo, fuera del `with`:

```python
def upgrade(connection: sqlite3.Connection, folder: Path) -> None:
    """Bring the data of an earlier stage to this one in one transaction: all of it, or nothing."""
    old: list[Path] = []
```

```python
        if version == 5:
            connection.execute(DOCUMENTS)
            old = documents.move_old(connection, folder)
            version = 6
```

```python
    # The files are not part of the transaction, so the old ones leave only after it.
    for path in old:
        path.unlink()
```

En `prepare`, llama a `upgrade(connection, folder)`, y usa `TABLES + DOCUMENTS +` en el lugar de `TABLES +`. Si el programa se detiene a la mitad, los archivos viejos siguen ahí, y el próximo inicio lo hace de nuevo. Agrega la prueba de la mudanza:

```python
def test_old_documents_move_without_loss(portal, log_in):
    folder = portal.state.folder / "documents" / "1"
    folder.mkdir()
    (folder / "invoice.pdf").write_bytes(PDF)
    (folder / "page.html").write_bytes(PAGE)
    with closing(connect(portal.state.folder)) as db, db:
        db.execute("DROP TABLE documents")
        db.execute("PRAGMA user_version = 5")
    prepare(portal.state.folder)
    ana = log_in("ana")
    old = [ana.get("/orders/1/document", params={"name": name}) for name in ("invoice.pdf", "page.html")]
    assert [answer.content for answer in old] == [PDF, PAGE]
    assert [answer.headers["content-type"] for answer in old] == ["application/pdf", "application/octet-stream"]
    assert not list(folder.iterdir())
```

Tu prueba `test_an_old_password_is_protected_before_the_login` arma datos de una etapa anterior, que no tenía esa tabla. Agrégale esta línea, encima de la de `PRAGMA user_version = 3`:

```python
        db.execute("DROP TABLE documents")
```

Ejecuta las pruebas. Después detén el portal, haz una copia de tus datos e inícialo de nuevo:

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py file-outside-the-folder
cp -r data data-before
python -m app
```

## Resultados esperados

Antes de la corrección, el portal envía la base de datos:

```text
E           AssertionError: assert 200 == 404
```

Después de ella, las pruebas pasan, y el verificador no encuentra problemas. El pedido 1 todavía muestra sus dos documentos. En `data/documents`, cada uno tiene ahora un nombre como este, y la carpeta `1` está vacía:

```text
5f04cc53edf85eff1ec36defd3e10b13
```

Cuando hayas comprobado los documentos, borra `data-before`.

## Errores comunes

"table documents already exists": falta la línea `DROP TABLE documents` en una prueba que arma datos viejos. "missing 1 required positional argument: 'folder'": `prepare` todavía llama a `upgrade` sin él. Llamar a `is_relative_to` sin `resolve`: compara textos y no entiende los dos puntos. Borrar los archivos viejos dentro de la transacción: si falla, la tabla vuelve atrás y los archivos no.

## Seguridad

La demostración lee la base de datos de tu propia práctica, y no hace falta nada más. No reúnas otros archivos del equipo para que parezca peor. En un informe real, basta un archivo inofensivo fuera de la carpeta.

## Actividad guiada

1. Un colega resuelve la ruta y después escribe `str(path).startswith(str(folder))`. Con la carpeta `documents/1`, encuentra una ruta que pasa y no debería. ¿Cuándo importa en un portal con muchos pedidos?
2. ¿En qué orden escribe `keep` la fila y el archivo? Di qué queda si el disco está lleno en el segundo paso, y qué quedaría con el orden contrario.
3. El identificador del archivo es aleatorio y largo. ¿Puede el portal ofrecer ahora `/documents/IDENTIFIER` sin preguntar quién está ahí?

Compara con la [respuesta](../answers/README.es.md#rutas-que-escapan).

## Resumen

Un nombre de fuera puede ser una ruta. Si debes usarlo, resuélvelo primero y después comprueba que está dentro. Mejor: elige tú el nombre del archivo y guarda el otro como texto en una tabla. Muda los datos viejos en pasos que se puedan repetir, y borra la copia vieja al final.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Recibir archivos](../receiving-files/README.es.md) · [Siguiente: Archivos comprimidos](../archives-and-their-contents/README.es.md)

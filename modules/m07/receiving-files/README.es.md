# Recibir archivos

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Aceptar documentos por contenido y tamaño, y no abrirlos nunca como páginas

## Prerrequisitos

[Guardar menos datos personales](../../m06/keeping-less-personal-data/README.es.md) y tu carpeta `my-stockgate`, con las correcciones de M06. **No** borres la carpeta `data` en este módulo. Opcional: [formularios y multipart](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m03/forms-and-multipart/README.es.md) en la guía de HTTP.

## Conceptos

El portal espera una factura y acepta cualquier cosa. Ana envía una página, `invoice.html`. Carla hace clic en ella, y el navegador la muestra en la dirección del portal. La política de M05 detiene sus scripts, pero no su texto: "Tu sesión terminó. Llama al 555-0666". Carla no tiene motivo para dudar.

¿Quién dice qué es un archivo? Hay tres voces, y el visitante escribe todas:

- **El tipo**, en el encabezado `Content-Type` del formulario. Es un texto que cualquier programa puede cambiar, así que ni lo leemos.
- **El final del nombre.** Decide qué programa abre el archivo en la computadora de Carla.
- **Los primeros bytes.** Un PDF empieza con `%PDF-`. Es más difícil equivocarse en ellos por accidente, y es fácil escribirlos a propósito.

Entonces aceptamos una lista corta de tipos y pedimos que los primeros bytes y el final del nombre coincidan. Eso es para quien envía. Para quien lee, hay otra defensa, que funciona aunque falle la primera: la respuesta dice [`Content-Disposition: attachment`](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Disposition), y el navegador guarda el archivo y no lo muestra como página. Con `nosniff`, de M05, tampoco adivina otro tipo.

Un disco también se acaba. Limitamos el tamaño, el número de documentos de un pedido, y un nombre a un documento, para que nadie reemplace una factura en silencio.

## Ejemplos

Crea un archivo `page.html` con esta línea, inicia el portal, envíalo como `ana` en el pedido 1 y haz clic en su nombre. Envía también un PDF pequeño tuyo, sin nada privado. La próxima lección usa los dos:

```html
<h1>Your session ended</h1><p>Call 555-0666</p>
```

La demostración, en `tests/test_security.py`:

```python
PDF = b"%PDF-1.7 practice"
PAGE = b"<h1>Your session ended</h1>"


def send(person, name, content=PDF):
    return person.post("/orders/1/documents", files={"document": (name, content)}).status_code


@pytest.mark.parametrize("name, content, status", [
    ("invoice.pdf", PDF, 200), ("photo.PNG", b"\x89PNG\r\n\x1a\n practice", 200),
    ("page.html", PAGE, 415), ("invoice.pdf", PAGE, 415), ("page.html", PDF, 415),
])
def test_the_content_and_the_name_decide(log_in, name, content, status):
    assert send(log_in("ana"), name, content) == status


def test_a_document_is_a_file_to_save(log_in):
    ana = log_in("ana")
    send(ana, "invoice.pdf")
    headers = ana.get("/orders/1/document", params={"name": "invoice.pdf"}).headers
    assert headers.get("content-disposition") == 'attachment; filename="invoice.pdf"'
```

Crea `app/documents.py`:

```python
"""Documents: checked by their content, and always sent as a file to save."""
import re
from pathlib import Path

from fastapi import HTTPException

LARGEST = 5 * 1024 * 1024
MOST = 20
# How each kind begins, and the ends that its name may have.
KINDS = {
    "application/pdf": (b"%PDF-", (".pdf",)),
    "image/png": (b"\x89PNG\r\n\x1a\n", (".png",)),
    "image/jpeg": (b"\xff\xd8\xff", (".jpg", ".jpeg")),
}
# A document of an earlier stage may be of any kind. This one says only "bytes".
UNKNOWN = "application/octet-stream"


def shown_name(filename: str) -> str:
    """The name that people see, without folders and Windows drives."""
    name = re.split(r"[/\\:]", filename)[-1].strip()
    if not 1 <= len(name) <= 100 or not name.isprintable():
        raise HTTPException(422, "The name of the document needs 1 to 100 common characters")
    return name


def kind_of(content: bytes, name: str) -> str | None:
    """The content decides. The type that the browser sent is not even read, because the visitor writes it."""
    for kind, (start, ends) in KINDS.items():
        if content.startswith(start) and name.lower().endswith(ends):
            return kind
    return None


def save(folder: Path, filename: str, content: bytes) -> None:
    name = shown_name(filename)
    if len(content) > LARGEST:
        raise HTTPException(413, "The document is larger than 5 MB")
    if kind_of(content, name) is None:
        raise HTTPException(415, "Send a PDF, PNG or JPEG file, with the right end in its name")
    found = [path.name for path in folder.iterdir()]
    if len(found) >= MOST:
        raise HTTPException(409, f"This order already has {MOST} documents")
    if name in found:
        raise HTTPException(409, "This order already has a document with this name")
    (folder / name).write_bytes(content)
```

En `app/orders.py`, agrega `from app import documents` y borra `import re` y la función `only_name`. En `add_document`, las líneas después de `folder.mkdir(exist_ok=True)` pasan a ser:

```python
    # One byte more than the limit is enough to know that it is too large.
    content = document.file.read(documents.LARGEST + 1)
    documents.save(folder, document.filename or "", content)
    return go_to(f"/orders/{order_id}")
```

Y la última línea de `read_document`:

```python
    # `filename` makes it an attachment: the browser saves the file, and never opens it as a page of the portal.
    return FileResponse(path, media_type=documents.UNKNOWN, filename=path.name)
```

Algunas pruebas más viejas envían un texto, `note.txt`, y ahora el portal hace bien en rechazarlo. En `tests/test_access.py`, `tests/test_browser.py` y `tests/test_security.py`, reemplaza `note.txt` por `note.pdf`, `name.txt` por `name.pdf`, y `b"practice"` por `b"%PDF-1.7 practice"`. En `tests/test_portal.py`, borra `test_a_document_stays_in_its_folder` y `test_a_name_never_leaves_the_folder_on_windows`, con los imports de `only_name` y `PureWindowsPath`. Describen una función que ya no existe, y la próxima lección escribe una prueba más fuerte en su lugar.

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py page-sent-as-a-document
```

## Resultados esperados

Antes de la corrección, cuatro pruebas fallan. Dos de los motivos:

```text
E       AssertionError: assert 200 == 415
E       assert None == 'attachment; filename="invoice.pdf"'
```

Después de ella, todas pasan, y el verificador muestra:

```text
1 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

Haz clic otra vez en el viejo `page.html`. Sigue ahí, pero ahora el navegador lo guarda. Los comandos de este módulo se ejecutaron en Linux.

## Errores comunes

Rechazar solo `.html`: un dibujo `.svg` también es una página, y la lista de finales malos nunca termina. Creer en `document.content_type`: lo escribió el visitante. Leer el archivo entero y medirlo después: la memoria ya se usó. Mirar solo los primeros bytes: un archivo puede empezar como PDF y llamarse `invoice.html`.

## Seguridad

Usa solo archivos inofensivos en la práctica, como esta página. No descargues un documento malicioso real "para probar": puede atacar tu propia computadora cuando lo abres.

## Actividad guiada

1. Escribe una prueba para los límites: un documento con un byte de más recibe 413, un nombre repetido recibe 409, y un documento más que el máximo también. Usa `monkeypatch` para hacer pequeños los límites.
2. Un archivo empieza con `%PDF-`, se llama `invoice.pdf` y contiene algo que ataca un lector de PDF viejo. ¿Pasa? ¿Quién está en peligro, y qué le propondrías a Nortefrio?
3. Los proveedores piden enviar sus precios en CSV. Un CSV no tiene primeros bytes propios. Decide cómo debe recibirlo el portal.

Compara con la [respuesta](../answers/README.es.md#recibir-archivos).

## Resumen

Acepta una lista corta de tipos, comprueba el contenido y el nombre juntos, y limita tamaño y cantidad. Después envía todo documento como archivo para guardar. Las dos defensas no dependen una de la otra, y ninguna dice que un archivo es inofensivo.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Siguiente: Rutas que escapan](../paths-that-escape/README.es.md)

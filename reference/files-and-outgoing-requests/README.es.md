# Archivos y peticiones externas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Qué comprobar en un archivo, una ruta, un archivo comprimido, una dirección o un aviso que vino de afuera.

## File Type Check

Acepta un documento por sus primeros bytes y el final de su nombre juntos, e ignora el tipo que envió el navegador.

**Forma**

```python
KINDS = {"type to answer": (b"first bytes", (".end", ".other-end"))}
```

**Ejemplo**

```python
def kind_of(content: bytes, name: str) -> str | None:
    """The content decides. The type that the browser sent is not even read, because the visitor writes it."""
    for kind, (start, ends) in KINDS.items():
        if content.startswith(start) and name.lower().endswith(ends):
            return kind
    return None
```

**Cuidado:** Un archivo que empieza bien todavía puede dañar al programa que lo abre. Esta comprobación no reemplaza a un antivirus ni a una conversión.

**Aprende:** [Recibir archivos](../../modules/m07/receiving-files/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)

## Content-Disposition: attachment

Le pide al navegador que guarde un documento y no lo abra como una página de tu origen.

**Forma**

```http
Content-Disposition: attachment; filename="name.pdf"
```

**Ejemplo**

```python
# `filename` makes it an attachment: the browser saves the file, and never opens it as a page of the portal.
return FileResponse(path, media_type=kind, filename=name)
```

**Cuidado:** Envía también `X-Content-Type-Options: nosniff`. No escribas este encabezado uniendo textos con un nombre de un visitante: deja que lo haga el framework.

**Aprende:** [Recibir archivos](../../modules/m07/receiving-files/README.es.md) · [Documentación](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Disposition)

## Path Containment

Comprueba que una ruta construida con un texto de afuera sigue dentro de su carpeta, después de resolver `..`, enlaces y rutas completas.

**Forma**

```python
path = (folder / name).resolve()
if not path.is_relative_to(folder.resolve()):
    raise ValueError("outside the folder")
```

**Ejemplo**

```python
identifier = secrets.token_hex(16)
db.execute("INSERT INTO documents (id, order_id, name, kind) VALUES (?, ?, ?, ?)",
           (identifier, order_id, name, kind))
(folder / "documents" / identifier).write_bytes(content)
```

**Cuidado:** Quitar `..` del texto no basta, y `is_relative_to` sin `resolve` solo compara textos. El ejemplo es más fuerte: el nombre del visitante nunca se convierte en una ruta.

**Aprende:** [Rutas que escapan](../../modules/m07/paths-that-escape/README.es.md) · [Documentación](https://docs.python.org/3/library/pathlib.html)

## ZIP Inspection

Mira la cantidad, el tamaño y las rutas de los archivos de un archivo comprimido antes de extraer alguno.

**Forma**

```python
with zipfile.ZipFile(path) as archive:
    entries = archive.infolist()
```

**Ejemplo**

```python
if len(entries) > MOST or sum(entry.file_size for entry in entries) > LARGEST:
    raise ValueError("too many files, or too large")
with archive.open(entries[0]) as file:
    content = file.read(LARGEST + 1)  # count the real bytes too
```

**Cuidado:** `file_size` es lo que el archivo dice de sí mismo, así que limita también los bytes que realmente lees. Si tu servicio no necesita archivos comprimidos, recházalos, como hace Stockgate.

**Aprende:** [Archivos comprimidos](../../modules/m07/archives-and-their-contents/README.es.md) · [Documentación](https://docs.python.org/3/library/zipfile.html)

## SSRF Allowlist

Llama solo a los orígenes que están en los ajustes. Sin esto, un visitante hace que tu servidor llame a direcciones dentro de tu red.

**Forma**

```text
scheme, host and port, compared whole with a list; no redirect; a limit of time and size
```

**Ejemplo**

```python
if origin not in carriers():
    raise Refused("This is not the address of a known carrier")
```

**Cuidado:** Una lista de direcciones malas falla: el mismo equipo tiene muchos nombres y números. Una redirección de una dirección buena puede llevar adentro, así que no la sigas.

**Aprende:** [Un cliente externo seguro](../../modules/m07/a-safe-outgoing-client/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)

## Resolved Address Check

Comprueba el número detrás de un nombre y se conecta a ese mismo número, porque quien es dueño del nombre puede cambiar adónde lleva.

**Forma**

```python
ip_address(number).is_global
```

**Ejemplo**

```python
found = [str(entry[4][0]) for entry in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)]
if not found or not all(ip_address(number).is_global for number in found):
    raise Refused("The carrier has an address that the portal does not call")
```

**Cuidado:** Comprobar el nombre y después darle el nombre al cliente pregunta dos veces, y la segunda respuesta puede ser otra. Conéctate al número comprobado, y mantén el nombre para el certificado.

**Aprende:** [Un cliente externo seguro](../../modules/m07/a-safe-outgoing-client/README.es.md) · [Documentación](https://docs.python.org/3/library/ipaddress.html)

## Webhook Signature

Demuestra que un aviso vino del socio: un HMAC del identificador, de la hora y de los bytes exactos del cuerpo.

**Forma**

```http
webhook-id: identifier of the notice
webhook-timestamp: seconds since 1970
webhook-signature: v1,base64 of the HMAC
```

**Ejemplo**

```python
def sign(key: str, notice: str, moment: str, body: bytes) -> str:
    text = f"{notice}.{moment}.".encode() + body
    return "v1," + base64.b64encode(hmac.digest(key.encode(), text, "sha256")).decode()
```

**Cuidado:** Compruébala antes de interpretar el cuerpo. Rechaza una hora antigua y un identificador que ya viste, o una copia de un aviso bueno funciona otra vez. Demuestra quién lo envió, y no que el contenido sea correcto.

**Aprende:** [Webhooks firmados](../../modules/m07/signed-webhooks/README.es.md) · [Documentación](https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md)

## Concurrency Limit

Da pocos lugares al trabajo costoso, para que algunas peticiones no puedan detener el servicio para todos. Quien no encuentra lugar recibe 503.

**Forma**

```http
HTTP/1.1 503 Service Unavailable
Retry-After: 5
```

**Ejemplo**

```python
# Each password costs 16 MB of memory and a processor. Each call to a carrier can hold a thread for seconds.
PASSWORDS = Turns(places=4, seconds=5)
OUTGOING = Turns(places=4, seconds=1)
```

**Cuidado:** Mide primero qué petición cuesta más. Un límite en el programa no detiene una avalancha de peticiones: eso pide otro delante de él. Limita también el tamaño del cuerpo.

**Aprende:** [Límites para el trabajo costoso](../../modules/m07/limits-on-expensive-work/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Denial_of_Service_Cheat_Sheet.html)

---

[Guía](../../docs/localized/README.es.md) · [Referencia](../README.es.md) · [Anterior: Elecciones de criptografía](../cryptography-choices/README.es.md) · [Siguiente: Dependencias y herramientas](../dependencies-and-tools/README.es.md)

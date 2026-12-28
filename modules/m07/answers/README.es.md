# M07: Respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Recibir archivos

1. Una solución. Necesita `from app import documents` al inicio:

```python
def test_the_size_and_the_number_have_limits(log_in, monkeypatch):
    ana = log_in("ana")
    monkeypatch.setattr(documents, "LARGEST", len(PDF))
    monkeypatch.setattr(documents, "MOST", 2)
    assert send(ana, "large.pdf", PDF + b"!") == 413
    assert [send(ana, name) for name in ("a.pdf", "a.pdf", "b.pdf", "c.pdf")] == [200, 409, 200, 409]
```

2. Pasa. El portal comprueba cómo empieza el archivo y no entiende el resto. El servidor está a salvo, porque nunca abre el archivo. En peligro está quien lo abre: Carla. Algunas propuestas: mantener actualizados los lectores de PDF; analizar cada documento con un antivirus antes de que otra persona pueda leerlo, sabiendo que encuentra sobre todo lo que ya se conoce; o convertir el documento en imágenes en un servicio aislado y mostrar solo esas. La [OWASP File Upload Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) describe estas capas. Una buena respuesta dice que pasa, señala a quien lee como víctima y da el límite de su propuesta. Stockgate no hace nada de esto, y su equipo debe saberlo.

3. Un ejemplo: no guardar el archivo. El portal lee el CSV en el momento, con un límite de tamaño y de líneas, valida cada línea como hace con un formulario (un pedido de esta empresa, todavía abierto, con un precio posible) y guarda solo los precios. Si una línea está mal, rechaza todas y dice cuál es. El texto nunca se convierte en un documento que alguien abre. Una buena respuesta nota que un CSV son datos para validar, y no algo para guardar y mostrar. Si un día el equipo también exporta CSV, una celda que empieza con `=` puede ejecutarse como fórmula en la hoja de cálculo de quien lee.

[Volver a la lección](../receiving-files/README.es.md)

## Rutas que escapan

1. `../10/contract.pdf` termina en `documents/10/contract.pdf`, y ese texto empieza con `documents/1`. Quien puede abrir el pedido 1 lee los documentos de los pedidos 10 a 19, y 100 a 199, de cualquier empresa. Con cuatro pedidos nadie lo nota, y con el décimo aparece el fallo. `is_relative_to` compara partes enteras de la ruta, así que 1 y 10 son distintos.

2. Primero la fila, después el archivo. Con el disco lleno, escribir el archivo falla, la petición termina en error, y la fila nunca se guarda. Quizá quede una parte de un archivo, con un nombre que nadie usa. Con el orden contrario, puede quedar un archivo completo sin fila, que también es solo espacio perdido. Lo que no debe existir es una fila sin su archivo, porque una persona haría clic en ella. Por eso el commit va al final. Una buena respuesta busca lo que ve la persona después del error. Un programa podría buscar, una vez al día, archivos sin fila.

3. No. Es otra vez la pregunta de M04. El identificador es difícil de adivinar, y aun así puede salir en un mensaje, en un log o en el historial de un navegador. El nombre aleatorio protege el disco, y `mine.find` protege el pedido. Mantén los dos.

[Volver a la lección](../paths-that-escape/README.es.md)

## Archivos comprimidos

1. Los nombres son `invoice.pdf` e `Invoice.pdf`. Una carpeta de Windows normalmente los trata como el mismo nombre, así que el segundo toma el lugar del primero, y la persona ve otro precio. Quien revisó el primer archivo aprobó algo que ya no está ahí. Una solución, al comienzo de `check_list`:

```python
    names = [entry.filename.lower() for entry in entries]
    if len(set(names)) != len(names):
        raise Refused("the same name twice")
```

```text
good.zip     2 file(s) read
twice.zip    refused: the same name twice
```

2. `shown_name` y `kind_of`, y después `keep`, que da el nombre aleatorio. En realidad, llamar a `save` para cada archivo hace todo eso y aplica el tamaño de un documento. `MOST` también cuenta: un comprimido con 15 archivos no entra en un pedido que ya tiene 10. Una buena respuesta usa las mismas funciones que el envío común. Un segundo camino con reglas propias es un segundo lugar para olvidar una.

3. Un ejemplo. Opción A: el formulario acepta varios archivos a la vez, y cada uno pasa por `save`. El costo es un cambio pequeño en la página, y Bruno tiene que extraer su ZIP. Opción B: el portal abre el ZIP, con los límites de esta lección. El costo es más código para probar y mantener, para cada formato que alguien pida después. Recomendamos A, porque le da a Bruno lo que necesita, que es enviar muchos archivos, y no abre una puerta nueva. Una buena respuesta encuentra la necesidad detrás de la solicitud, y no promete que B es imposible.

[Volver a la lección](../archives-and-their-contents/README.es.md)

## Direcciones que vienen de visitantes

1. Una solución:

```python
def allowed(address):
    """Look at the number behind the name, and accept only the public internet."""
    parts = urlsplit(address)
    found = socket.getaddrinfo(parts.hostname, parts.port or 80)
    return all(ipaddress.ip_address(entry[4][0]).is_global for entry in found)
```

Ahora solo pasa `carrier.example`. Este filtro mira el destino y no el texto, y es una mejora real.

2. Agrega `http://carrier.example:OUTSIDE/moved` y `http://changing.example:INSIDE/`:

```text
http://carrier.example:OUTSIDE/moved   INSIDE: only for this machine
http://changing.example:INSIDE/        INSIDE: only for this machine
```

La primera muestra una comprobación hecha una vez, para un viaje que tiene dos partes. La segunda muestra la comprobación de una cosa y el uso de otra: el filtro preguntó el número, y el cliente preguntó de nuevo. Esto tiene un nombre, DNS rebinding. La [hoja de OWASP sobre SSRF](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html) describe las dos. Una buena respuesta no intenta escribir un tercer filtro de nombres: dice que el cliente también tiene que cambiar.

3. El portal muestra el texto del archivo, sin ningún servidor. `urllib.request` también abre `file://`, así que este campo lee los archivos del equipo, incluida la base de datos que protegieron las últimas lecciones. La función se escribió para abrir páginas web, y nadie lo dijo en el código. Una buena respuesta nota que el esquema también es una elección del visitante.

[Volver a la lección](../addresses-from-visitors/README.es.md)

## Un cliente externo seguro

1. Una solución. Necesita `import time`:

```python
def test_the_whole_call_has_one_limit_of_time(carrier, log_in, monkeypatch):
    def slow(self):
        self.send_response(200)
        self.end_headers()
        for _ in range(100):
            self.wfile.write(b".")
            time.sleep(0.05)

    monkeypatch.setattr(CarrierPage, "do_GET", slow)
    monkeypatch.setattr(outgoing, "SECONDS", 0.5)
    ana, start = log_in("ana"), time.monotonic()
    assert track(ana, f"http://127.0.0.1:{carrier.server_port}/").status_code == 400
    assert time.monotonic() - start < 3
```

La línea es `limit.start()`. Sin ella, cada byte llega a tiempo, la llamada dura cinco segundos, y la prueba falla. Una buena prueba mide el tiempo, y no solo el status.

2. Que el transportista controla todos los nombres debajo de su dominio, hoy y mañana, y confía en todos los que pueden crear uno. Muchas veces es falso: un nombre olvidado puede apuntar a un servicio que ahora alquila otra persona, y algunas empresas dan un nombre a cada cliente. El portal también tendría que comparar las partes del host, y no el final del texto, porque `evilcarrier.example` termina en `carrier.example`. Una buena respuesta pregunta con qué frecuencia cambia de verdad la dirección. Dos líneas exactas en una configuración son más baratas que esa promesa.

3. Quien escribió un número en la configuración eligió ese equipo, y un número no cambia de significado. Quien escribió un nombre confió en su dueño, que puede apuntarlo a cualquier lugar después. Por eso un nombre tiene que llevar a la internet pública cada vez. El costo: un servicio interno real necesitaría su número aquí, o una regla propia.

[Volver a la lección](../a-safe-outgoing-client/README.es.md)

## Webhooks firmados

1. Falla `test_a_refused_change_does_not_use_the_notice`. El primer intento se rechaza con 409, pero su identificador ya está guardado. Cuando el transportista lo envía de nuevo, después de la aprobación, el portal responde "already received" y no cambia nada. En la vida real, el pedido queda como aprobado para siempre, y los dos sistemas dicen que todo salió bien.

2. Una solución:

```python
def test_a_notice_of_the_future_is_not_accepted_twice(visitor, log_in, carrier_notice, moving):
    notice = carrier_notice({"order": 1, "status": "sent"}, moment=moving.time + 4 * 60)
    assert visitor.post("/webhooks/deliveries", **notice).json() == {"status": "received"}
    moving.time += 8 * 60
    log_in("bruno")
    assert visitor.post("/webhooks/deliveries", **notice).json() == {"status": "already received"}
```

El aviso se hizo "dentro de cuatro minutos", así que su hora vale hasta dentro de nueve minutos. Con solo cinco minutos de memoria, el portal olvida el identificador en el inicio de sesión de Bruno, y una copia pasa las tres preguntas. Aquí la regla de los estados la rechaza con 409, y otro tipo de aviso, como "agrega 10 cajas", se haría dos veces.

3. Un ejemplo. El atacante puede marcar como enviado o entregado cualquier pedido ya aprobado, de cualquier empresa. No puede aprobar, cambiar un precio, leer un pedido ni hacer retroceder uno. Primero, Nortefrio quita la clave de la configuración y reinicia el portal: desde ese momento, todo aviso recibe 401. Es el caso de M06 en el que nadie espera. Después acuerda una clave nueva por un contacto conocido, y compara las entregas desde la invasión con los papeles del almacén. Una buena respuesta separa lo que la firma demuestra de lo que es verdad, y termina con una lista de pedidos para revisar.

[Volver a la lección](../signed-webhooks/README.es.md)

## Límites para el trabajo costoso

1. Un inicio de sesión tarda unos 0.15 s, así que 60 necesitan unos 9 segundos en un solo lugar. Algunos esperan más de 5 segundos, y reciben 503. Nuestra ejecución:

```text
60 logins together: {401: 51, 503: 9}, in 8.3 s
ana waited 3.3 s for her orders
```

Ana espera más, y no menos: los hilos hacen fila para el único lugar, y la página de pedidos también necesita un hilo. Menos lugares protegen el procesador, y una espera más corta protege los hilos. Una buena respuesta predice algunos 503 a partir de los números, y explica a Ana.

2. Hasta 32, porque cada proceso tiene sus propios 4 lugares. Un ejemplo de división:

- Lugares: en el portal, que sabe qué trabajo es costoso. Con 8 procesos, quizá 1 lugar en cada uno.
- Tamaño del cuerpo: en los dos. El proxy rechaza antes de que el portal gaste algo, y el portal sigue protegido si alguien llega a él por otro camino.
- Intentos de contraseña: en el portal, porque la cuenta está en la base de datos que comparten todos los procesos, y solo el portal conoce el nombre. El proxy puede agregar un límite de peticiones por dirección.

Una buena respuesta nota que un límite en la memoria de un proceso se multiplica por el número de procesos. Y ningún límite de aquí detiene una inundación desde miles de equipos: eso necesita la ayuda del proveedor de la red.

3. Falla `test_a_slow_carrier_does_not_hold_the_database`. En el portal real, cualquier visita de Bruno escribe la hora de su sesión, así que hasta abrir una página espera la llamada de Ana. Python espera 5 segundos por una base de datos bloqueada, y después Bruno recibiría un error 500. Una empresa lenta de fuera detiene a todos los de dentro.

[Volver a la lección](../limits-on-expensive-work/README.es.md)

## Fallar de forma segura

1. Al principio, todo se permite, también en el día malo. Una solución, que está en `fixed.py`:

```python
def signature_is_right(body, sent, key):
    if not key:
        return False
    return hmac.compare_digest(hmac.new(key, body, hashlib.sha256).hexdigest(), sent)


def is_blocked(name, read_blocked):
    """An error goes up, and the login ends without a session."""
    return name in read_blocked()


def may_approve(role, price, limits):
    """A role without a limit may approve nothing."""
    return role in limits and price <= limits[role]


def is_recent(sent_at, now):
    try:
        return abs(now - int(sent_at)) <= 300
    except ValueError:
        return False


def needs_second_factor(setting):
    if setting not in ("on", "off"):
        raise ValueError("the second factor must be on or off")
    return setting == "on"


def message_of_the_day(read_message):
    """This one protects nothing, so the page may live without it."""
    try:
        return read_message()
    except OSError:
        return ""
```

```text
                     good day bad day
signature_is_right   allowed  refused
is_blocked           allowed  stopped: the database does not answer
may_approve          allowed  refused
is_recent            allowed  refused
needs_second_factor  allowed  stopped: the second factor must be on or off
message_of_the_day   allowed  allowed
```

`stopped` también es seguro: el error sube, y nadie entra. La que se deja es `message_of_the_day`, porque una página sin saludo no daña a nadie. Una buena respuesta dice, para cada función, qué ganaría el visitante en el día malo. También tiene un motivo para la que dejó.

2. El primer cambio lo detecta `test_a_check_that_fails_never_opens_the_door`: sin clave, el aviso recibe 200 y no 401. El segundo no se detecta, y las páginas todavía responden 500. `check_access` dejó pasar la petición, pero no dejó ninguna persona en `request.state`, y cada función pide esa persona. Había dos puertas, y solo una estaba abierta. Es tanto suerte como diseño: una página nueva que olvidara a la persona se mostraría a cualquiera. Una buena respuesta no se detiene en "las pruebas pasan", y dice cuál era la segunda puerta.

3. Las pruebas de la etapa pasan en tu portal. Las diferencias que quedan deben ser pequeñas: el número de la versión, comentarios, el orden de funciones e imports, y lo que hiciste a tu manera. Mira cada una y decide si es una elección o algo que olvidaste.

[Volver a la lección](../failing-safely/README.es.md)

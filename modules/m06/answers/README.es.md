# M06: Respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Hash, firma o cifrado

1. Un ejemplo:

- (a) Hash. ¿Cambió por accidente? Si un atacante puede cambiar la copia y el hash juntos, no basta, y un HMAC es mejor.
- (b) HMAC. ¿Viene de alguien que tiene nuestra clave? Solo hay dos lados, y cada uno confía la clave al otro. Una firma también sirve.
- (c) Cifrado. ¿Quién puede leerlo? Los empleados necesitan recuperar el número, así que un hash no sirve.
- (d) Firma. ¿Quién lo hizo? Con un HMAC, miles de personas necesitarían la clave, y cualquiera podría sellar un programa falso.
- (e) Un hash rápido. El portal solo compara, y nadie puede probar 256 bits aleatorios.
- (f) Un hash lento con sal. El portal también solo compara, pero una persona eligió el texto, así que se puede adivinar. La próxima lección lo hace.

2. Para calcular los seis dígitos, el portal necesita el propio secreto, y un hash no lo devuelve. Con la clave en la misma base de datos, nada cambia: quien copia el archivo copia los dos. La clave debe vivir fuera, por ejemplo en una configuración del equipo o en un servicio que guarda claves. Así, una copia de la base de datos, o de su copia de seguridad, no entrega los secretos.

3. Por ejemplo: quien ejecuta comandos en el equipo del portal lee la clave y la base de datos, y un fallo que haga que el portal muestre el valor después de abrirlo no necesita clave. Una buena respuesta nombra dos ataques que alcanzan el programa en ejecución, y no solo el archivo. También es correcto decir el costo: si la clave se pierde, nadie vuelve a abrir los secretos. Stockgate no cifra esta columna, porque usa solo la biblioteca estándar. En un servicio real, vale la pena.

[Volver a la lección](../choosing-the-right-tool/README.es.md)

## Actualizar contraseñas guardadas

1. Con nuestros números, SHA-256 necesita unos 3,4 segundos para la lista, y esa única pasada sirve para las 1000 personas, porque contraseñas iguales tienen hashes iguales. Con scrypt y sal, son 10 millones por 1000 por 0,159 segundos, unos 50 años. Un atacante real tiene muchos equipos, así que léelo como comparación y no como promesa. Las 1000 contraseñas comunes contra Ana tardan menos de 3 minutos. El hash lento protege una contraseña razonable y no salva una muy común. La regla de [Contraseñas que la gente puede usar](../../m03/passwords-people-can-use/README.es.md) sigue siendo necesaria.

2. Algunas personas ya tienen la forma nueva, y el número del archivo todavía es el viejo. En el próximo inicio, `upgrade` empieza otra vez y envuelve a todos, así que los primeros reciben un scrypt de un scrypt. Su contraseña correcta se rechaza, sin ningún error en el log. Los demás funcionan. En una transacción, el cambio de las contraseñas y el número se guardan juntos, o no se guarda nada.

3. Una solución. Funciona porque cada hash guarda sus propios números, así que los viejos siguen siendo legibles:

```python
def test_more_work_reaches_who_logs_in(portal, log_in, monkeypatch):
    monkeypatch.setattr(passwords, "COST", 5)
    log_in("ana")
    assert stored(portal, "ana").startswith("scrypt$5$")
    assert stored(portal, "bruno").startswith("scrypt$4$")
```

El archivo de pruebas necesita `from app import passwords` al inicio.

[Volver a la lección](../upgrading-stored-passwords/README.es.md)

## Números que nadie adivina

1. (a) `secrets`: el código abre una puerta. (b) `random`, si el cuestionario no tiene premio. Con un premio, alguien gana al saber el orden. (c) `random`, y con una semilla fija la prueba se repite. (d) `secrets`: el nombre del enlace es la única protección. (e) `random`: nadie gana acceso al adivinar la espera. La pregunta es siempre qué gana alguien al saber el valor antes.

2. Una hora tiene 3,6 millones de milisegundos, unos 22 bits. Nuestro equipo probó 3600 valores en unos 0.04 s, así que esperábamos unos 40 s para todos. Lo ejecutamos con un código del milisegundo más antiguo, y tardó 37 s. Con el minuto conocido, son 60 mil valores, unos 16 bits, y menos de un segundo. Un reloj más fino solo alarga la lista, y una lista sigue siendo una lista.

3. Una solución:

```python
import secrets

LETTERS = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"


def invitation_code() -> str:
    return "".join(secrets.choice(LETTERS) for _ in range(8))
```

Son 31 caracteres, casi 5 bits cada uno, así que ocho tienen unos 40 bits. Está bien para una persona que lo teclea, y es poco para un formulario que acepta cualquier número de intentos. El formulario necesita un límite, una vida corta y un solo uso, como en la recuperación de M03. La base de datos puede guardar un hash lento de él, porque 40 bits se pueden probar en una copia robada.

[Volver a la lección](../numbers-nobody-can-guess/README.es.md)

## Comprobar el otro lado

1. Una solución. Con `cafile`, la función no carga las autoridades del equipo:

```python
def only_ours(authority):
    return ssl.create_default_context(cafile=authority)


CLIENTS = (default, no_checks, no_name, one_more_authority, only_ours)
```

```text
partner   only_ours           has the key
impostor  only_ours           refused: unable to get local issuer certificate
neighbor  only_ours           refused: IP address mismatch, certificate is not valid for '127.0.0.1'.
```

Los tres resultados son iguales a los de `one_more_authority`. La diferencia no aparece en esta tabla: una autoridad pública que comete un error no puede engañar a este cliente. Es mejor para un programa que solo habla con un servidor interno. Es peor para uno que también llama a sitios públicos, porque los rechaza todos.

2. Un ejemplo de respuesta:

- (a) Llama al socio por un contacto conocido y pide la renovación. Si el informe no puede esperar, envíalo por otro medio acordado. No apagues la comprobación: hoy también es un buen día para un atacante.
- (b) Recibe el archivo de la autoridad del equipo que la mantiene, y cárgalo en el contexto de este cliente.
- (c) Llámalo por el nombre que está en el certificado, o pide un certificado que tenga esta dirección.
- (d) Activa las comprobaciones en un entorno de pruebas, mira qué error aparece y corrige su causa. Nadie habría notado un problema, porque el programa recibió la orden de no mirar. Trata las claves que envió como posiblemente conocidas, y cámbialas.

Una buena respuesta nunca deja una comprobación apagada "por ahora", y dice quién tiene que actuar.

3. Para Python: `verify=False`, `CERT_NONE`, `check_hostname`, `_create_unverified_context`. Fuera del código: `curl -k`, `curl --insecure`, `http.sslVerify` en Git y la variable `NODE_TLS_REJECT_UNAUTHORIZED` de Node.js. Una buena lista también cubre los scripts y las configuraciones, y no solo los archivos `.py`.

[Volver a la lección](../checking-the-other-side/README.es.md)

## Cambiar una clave en uso

1. Del lunes hasta el cambio del martes, se rechaza toda petición del sistema de contabilidad. Y borrar la clave de las notas no cambia nada en el portal. Un plan mejor: el lunes, el portal acepta la vieja y la nueva. El martes, o cualquier día después, el sistema de contabilidad cambia, y el equipo confirma que lee los pedidos. El viernes, si nadie usó la clave vieja, el portal acepta solo la nueva, y el equipo prueba que la vieja recibe 401.

2. La prueba:

```python
def test_the_use_of_the_old_key_is_written_without_the_key(visitor, monkeypatch, caplog):
    old, new = "o" * 32, "n" * 32
    monkeypatch.setenv("STOCKGATE_FEED_KEYS", f"{old},{new}")
    visitor.get("/feed/orders", headers={"X-Feed-Key": new})
    assert "old key" not in caplog.text
    visitor.get("/feed/orders", headers={"X-Feed-Key": old})
    assert "old key" in caplog.text and old not in caplog.text
```

Y una solución, en `app/partners.py`:

```python
import logging

log = logging.getLogger("stockgate")


@router.get("/feed/orders")
def feed(db: Database, x_feed_key: Annotated[str, Header()] = "") -> list[dict[str, str | int]]:
    """The accounting system of the company reads every order here."""
    accepted = keys(FEED_KEYS)
    if not is_one_of(x_feed_key, accepted):
        raise HTTPException(401, "Wrong key")
    if len(accepted) > 1 and is_one_of(x_feed_key, accepted[:1]):
        log.warning("the feed was read with the old key")
    return [dict(row) for row in every_order(db)]
```

3. No siempre. Un informe que corre una vez al mes no corrió en esa semana. Pregunta al socio qué programas usan la clave y con qué frecuencia, y espera el intervalo más largo. Una buena respuesta une el log con el conocimiento de quién usa la clave.

[Volver a la lección](../changing-a-key-in-use/README.es.md)

## Un secreto en el historial

1. Hay dos:

- `practice-only-blue-otter`, la clave de los informes. En `send.py`, desde `9297f80` hasta que `9b34a39` la quitó. En `notes.txt`, desde `823dfe2` hasta hoy.
- `practice-only-green-heron`, la contraseña de un servidor. En `try_server.py`, solo en la rama `try-new-server`, desde `1ee8368` hasta hoy.

2. Muestra tres commits:

```text
9b34a39 Remove the key from the code
1ee8368 Try the new server
9297f80 Send the report of the month
```

También encuentra líneas buenas, como `os.environ["REPORT_KEY"]`, así que una persona tiene que leer cada resultado. Se le escapa `notes.txt`, donde la palabra es `Key` y no `KEY`, y cualquier secreto con otro nombre. Las herramientas hechas para esto conocen la forma de las claves de muchos servicios. El módulo M08 usa herramientas que leen código.

3. La primera búsqueda, en el original, no muestra nada. Los otros dos todavía encuentran el commit:

```text
1ee8368 Try the new server
1ee8368 Try the new server
 try_server.py | 1 +
 1 file changed, 1 insertion(+)
```

La copia se hizo antes, y nadie puede borrarla desde aquí. Y el propio original todavía abre el commit por su número, hasta que Git limpie lo que ninguna rama usa. Borrar no es recuperar.

4. Un ejemplo:

- Avisar al responsable del servicio, por el canal del equipo para incidentes, sin el valor de la clave.
- Crear una clave nueva y rechazar la vieja ahora. Algunos informes pueden fallar hasta que el socio cambie, y el socio tiene que saberlo.
- Guardar los logs y buscar usos de la clave vieja desde `9297f80` desde direcciones que nadie conoce.
- Buscar otros secretos en todas las ramas y cambiarlos también. La contraseña del servidor es uno.
- Sacar la clave de `notes.txt` y dejar la decisión sobre el historial para el lunes, con el equipo.

Una buena respuesta cambia la clave antes de cualquier trabajo con Git, conserva la evidencia, busca más de un secreto y no espera al lunes para hacer las dos primeras cosas.

[Volver a la lección](../a-secret-in-the-history/README.es.md)

## Guardar menos datos personales

1. Un ejemplo. Los plazos son propuestas para discutir con el negocio:

| Dato | Para qué | Quién lo ve | Hasta cuándo |
|---|---|---|---|
| Teléfono | Llamar por un pedido | La persona y todos los empleados | Mientras la persona representa a la empresa |
| Comentarios | Acordar un pedido | La empresa del pedido y los empleados | Mientras se conserva el pedido |
| Documentos | Demostrar la entrega y el pago | La empresa del pedido y los empleados | El plazo que pide la ley o el contrato |
| Secreto del segundo factor | Calcular los códigos | La persona, una vez | Hasta que se apaga |

Cambios posibles: mostrar el teléfono solo a los empleados que atienden a ese proveedor, avisar a las personas que no escriban datos personales en un comentario, o borrar un secreto que se inició y nunca se confirmó, en `new_second_factor`. Una buena respuesta tiene una finalidad para cada línea, un plazo que termina con algún evento o fecha, y un cambio con su motivo.

2. Una solución. El código venció, y la carta que lo llevó sigue ahí:

```python
def test_a_letter_stays_for_its_time(portal, visitor, log_in, moving):
    visitor.post("/forgot", data={"name": "ana"})
    moving.time += 29 * 24 * 60 * 60
    log_in("bruno")
    assert count_rows(portal) == [1, 0, 0, 1]
```

3. Un ejemplo. Ese día, borra las sesiones, la contraseña, el secreto del segundo factor, los códigos, las cartas y el teléfono, para que nadie entre como Ana y nadie llame a quien se fue. Conserva los pedidos y sus documentos, que son de las empresas, y los comentarios, que explican lo que se acordó. Si el nombre en los comentarios no hace falta, pon "exproveedor" en su lugar.

Si borras solo la fila en `people`, las tablas `sessions`, `reset_codes` y `mail` conservan filas que no apuntan a nadie. SQLite no lo impide, porque el portal no activa su comprobación de referencias. Si quien se fue tenía el número más alto, la próxima persona recibe el mismo número y lee las cartas viejas. Una buena respuesta nombra datos para borrar, datos para conservar con un motivo, una cosa que se rompe y las copias fuera de la base de datos.

[Volver a la lección](../keeping-less-personal-data/README.es.md)

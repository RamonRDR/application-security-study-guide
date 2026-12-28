# Desafíos

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Cada desafío empieza en una carpeta nueva, con un servicio que tiene el problema. Ejecuta los comandos en la carpeta de la guía, con el entorno de tu Stockgate activo. Lee y prueba el servicio, cambia los archivos, ejecuta el verificador y solo entonces abre la solución. El verificador ataca tu versión y también la usa con normalidad. Tus nombres y tu texto pueden ser diferentes. Pasar el verificador no demuestra que el servicio es seguro.

## 1. El precio en la petición

**Junior** · **Dificultad:** básica · 15 minutos

Una tienda pequeña calcula presupuestos para sus clientes. Su página envía el código, la cantidad y el precio de cada producto, y alguien recibió un taladro por un centavo. Inicia el servicio con `python -m app`, en la carpeta nueva, y envía una petición a `http://127.0.0.1:8010/quotes`.

Al final:

- El total de `POST /quotes` usa el precio del catálogo, diga lo que diga la petición. La página de la tienda todavía envía `price`, así que una petición con ese campo debe aceptarse.
- Cada línea tiene de 1 a 100 unidades. Cualquier otra cantidad recibe 422.
- Un producto desconocido todavía recibe 422, y una petición honesta todavía recibe el mismo total.

```bash
python practice/exercise.py start m11/the-price-in-the-request ../the-price-in-the-request
```

**Archivos que cambian:** `app/main.py`

```bash
python practice/exercise.py check m11/the-price-in-the-request ../the-price-in-the-request
```

**Lecciones:** [Abusar de una regla de negocio](../modules/m04/abusing-a-business-rule/README.es.md), [Validar en la frontera](../modules/m02/validating-at-the-border/README.es.md)

## 2. El login que se va del sitio

**Junior** · **Dificultad:** básica · 20 minutos

La biblioteca Rowan envía a un visitante sin sesión a `/login?next=/books/12`, y después del login el lector vuelve a ese libro. Alguien mandó un correo con un enlace al login verdadero de la biblioteca. El lector escribió la tarjeta, y la página siguiente era una copia de la biblioteca en otro sitio, que pedía la tarjeta otra vez. Inicia el servicio con `python -m app`, en la carpeta nueva, y abre `http://127.0.0.1:8010/loans`. La tarjeta del ejercicio es `4417`.

Al final:

- `next` nunca lleva el navegador a otro sitio, en ninguna forma que un navegador entienda. Llega en dos lugares: el formulario que envía `POST /login`, y `GET /login` cuando el lector ya tiene una sesión.
- Una dirección de otro sitio se ignora. El login funciona como siempre, y la respuesta manda al lector exactamente a `/loans`.
- Toda ruta de la biblioteca todavía funciona y no cambia, con su query y su fragmento. Una de ellas tiene una dirección completa dentro de su query: `/books/12?from=https://example.org/list`.
- Las respuestas mantienen el estado 303, y una tarjeta desconocida todavía recibe 401.

```bash
python practice/exercise.py start m11/the-login-that-leaves ../the-login-that-leaves
```

**Archivos que cambian:** `app/main.py`

```bash
python practice/exercise.py check m11/the-login-that-leaves ../the-login-that-leaves
```

**Lecciones:** [Validar en la frontera](../modules/m02/validating-at-the-border/README.es.md), [En qué confía el navegador](../modules/m05/what-the-browser-trusts/README.es.md)

## 3. El diario que sabe las contraseñas

**Junior** · **Dificultad:** básica · 25 minutos

Un gimnasio escribe una línea por cada petición en `data/requests.jsonl`, para entender los problemas de su aplicación. El archivo va a la empresa de soporte cada noche. Inicia el servicio con `python -m app`, en la carpeta nueva, haz login como `nadia` con la contraseña `a towel and two weights` en `POST /login`, y lee el archivo.

Al final:

- Ninguna contraseña, token o código de invitación entra en el archivo, en ninguna petición: aceptada, rechazada o con un formulario equivocado. Tampoco entra ningún valor de la query, de las cabeceras o del cuerpo.
- Cada petición todavía tiene exactamente una línea de JSON, con estos campos: `method`; `route`, la dirección como la declara el código, como `/invitations/{code}`, o nulo cuando ninguna dirección coincide; `status`; `person`, el nombre del dueño del token, o nulo; `size`, los bytes del cuerpo.
- Un formulario con un campo equivocado recibe 422, y `problems` tiene el lugar de cada uno, como `body.password`. En las otras líneas, `problems` es una lista vacía.
- Las respuestas del servicio no cambian, y los rechazos todavía se escriben.

```bash
python practice/exercise.py start m11/the-diary-that-knows-passwords ../the-diary-that-knows-passwords
```

**Archivos que cambian:** `app/diary.py`

```bash
python practice/exercise.py check m11/the-diary-that-knows-passwords ../the-diary-that-knows-passwords
```

**Lecciones:** [Eventos que merecen una alerta](../modules/m08/events-worth-an-alert/README.es.md), [Guardar menos datos personales](../modules/m06/keeping-less-personal-data/README.es.md)

## 4. La hoja que calcula sola

**Junior** · **Dificultad:** básica · 25 minutos

Una asociación tiene un formulario público para voluntarios, y la oficina abre la lista en una hoja de cálculo, desde `GET /volunteers.csv`. Una mañana, una celda con el nombre de un voluntario mostró el número 2. Inicia el servicio con `python -m app`, en la carpeta nueva, envía `=1+1` como `name` en `POST /volunteers`, y lee el archivo.

Al final:

- En el archivo, un texto que empieza con `=`, `+`, `-`, `@`, una tabulación, un retorno de carro o un salto de línea tiene un apóstrofo delante, y nada más cambia: `=1+1` se vuelve `'=1+1`. Esto vale para `name`, `phone` y `note`.
- Un texto nunca empieza otra celda u otra línea, aunque tenga comas, comillas o saltos de línea. Quien lee el archivo como CSV encuentra el mismo texto otra vez.
- `hours` es un número, y una corrección como `-2` sigue siendo un número.
- El formulario acepta todo texto que acepta hoy, como un teléfono que empieza con `+44`. `GET /volunteers` muestra lo que la persona escribió, sin el apóstrofo.
- Los títulos de las columnas y las cabeceras de la respuesta siguen iguales.

```bash
python practice/exercise.py start m11/the-sheet-that-calculates ../the-sheet-that-calculates
```

**Archivos que cambian:** `app/sheet.py`

```bash
python practice/exercise.py check m11/the-sheet-that-calculates ../the-sheet-that-calculates
```

**Lecciones:** [Datos que se convierten en código](../modules/m02/data-that-becomes-code/README.es.md), [Scripts en un comentario](../modules/m05/scripts-in-a-comment/README.es.md)

## 5. Un cupón, dos pedidos

**Mid-level** · **Dificultad:** intermedia · 30 minutos

Una tienda de tés dio el cupón `WELCOME` a un cliente, y dos pedidos lo tienen. Todas las pruebas de la tienda pasan. El precio de la entrega viene de otra empresa y tarda dos segundos. Inicia el servicio con `python -m app`, en la carpeta nueva, y envía dos `POST /orders` con ese cupón desde dos terminales, con menos de dos segundos entre ellos. El cuerpo tiene `person`, `city` y `coupon`. Después lee `GET /orders`.

Al final:

- Un cupón lo usa un solo pedido, aunque varios lleguen en el mismo momento. Los otros reciben 409 y no se guardan.
- Cuando la entrega no tiene precio, el pedido recibe 503 y el cupón sigue siendo válido. La ciudad `Nowhere` causa esto.
- Ningún pedido espera mientras otro pregunta el precio de su entrega.
- Un cupón desconocido o usado todavía recibe 409, y los totales no cambian.
- `create_app` todavía recibe la carpeta de los datos y la función que pregunta el precio, en `app/main.py`.

```bash
python practice/exercise.py start m11/one-coupon-two-orders ../one-coupon-two-orders
```

**Archivos que cambian:** `app/main.py`

```bash
python practice/exercise.py check m11/one-coupon-two-orders ../one-coupon-two-orders
```

**Lecciones:** [Abusar de una regla de negocio](../modules/m04/abusing-a-business-rule/README.es.md), [Limitar los intentos de contraseña](../modules/m03/limiting-password-guesses/README.es.md)

## 6. Medio login

**Mid-level** · **Dificultad:** intermedia · 35 minutos

Un banco de ahorro tiene un login en dos etapas. `POST /login` recibe `person` y `password` y responde con un `token` y con `next`, que es `code` o `done`. `POST /login/code` recibe ese token en la cabecera `Authorization: Bearer`, y el código del teléfono. Una clienta dice que su dinero lo vio alguien que solo sabía la contraseña. Inicia el servicio con `python -m app`, en la carpeta nueva. Los códigos aparecen en la terminal. Las cuentas son `ines` con la contraseña `four boats at noon`, `rui` con `a kite over the hill`, y `otto` con `seven slow trains`, que no tiene segunda etapa.

Al final:

- Después de solo la contraseña, `/account`, `/movements` y `POST /email` responden 401, y nada cambia.
- La segunda etapa acepta solo el código que se envió para este login. La página todavía envía `person` con el código.
- La segunda etapa responde con un token nuevo. El de la primera etapa nunca abre nada.
- Un código funciona una vez, y después de tres códigos equivocados el login debe empezar de nuevo: cada intento posterior recibe 401.
- Quien no tiene segunda etapa todavía entra con la contraseña, y dos personas pueden hacer login al mismo tiempo.
- `create_app` todavía recibe la función que envía el código.

```bash
python practice/exercise.py start m11/half-a-login ../half-a-login
```

**Archivos que cambian:** `app/main.py`

```bash
python practice/exercise.py check m11/half-a-login ../half-a-login
```

**Lecciones:** [Un segundo factor](../modules/m03/a-second-factor/README.es.md), [Un solo lugar para decidir](../modules/m04/one-place-to-decide/README.es.md)

## 7. Una dirección que cualquiera escribe

**Mid-level** · **Dificultad:** intermedia · 30 minutos

Una petición de firmas acepta cinco firmas por hora de cada dirección. En una noche, recibió cuatro mil de la misma máquina. En producción, el servicio está detrás de dos máquinas de la ciudad, que añaden la dirección que vieron al final de la cabecera `X-Forwarded-For`. Inicia el servicio con `python -m app`, en la carpeta nueva, y pide `GET /address` con una cabecera tuya.

La función `visitor`, en `app/address.py`, mantiene su nombre y sus tres parámetros. Al final:

- Cuando la conexión no viene de uno de los `proxies`, su dirección es la del visitante, y la cabecera se ignora.
- Cuando viene de uno de ellos, el visitante es la última dirección de la cabecera que no está en `proxies`. Lo que está antes se ignora.
- La cabecera puede llegar en más de una línea. Todas ellas son una sola lista, en orden.
- Cuando en ese lugar hay un texto que no es una dirección, o cuando la cabecera falta o solo tiene `proxies`, la respuesta es la dirección de la conexión.
- Las direcciones IPv6 funcionan, cada visitante detrás del mismo proxy tiene un límite separado, y `POST /signatures` todavía responde 201, o 429 por encima del límite, hasta que pase una hora.

```bash
python practice/exercise.py start m11/an-address-anyone-can-write ../an-address-anyone-can-write
```

**Archivos que cambian:** `app/address.py`

```bash
python practice/exercise.py check m11/an-address-anyone-can-write ../an-address-anyone-can-write
```

**Lecciones:** [Limitar los intentos de contraseña](../modules/m03/limiting-password-guesses/README.es.md), [Fronteras de confianza](../modules/m01/trust-boundaries/README.es.md)

## 8. El boletín de otra persona

**Mid-level** · **Dificultad:** intermedia · 35 minutos

El sistema antiguo de una escuela de música tarda dos segundos por página, así que alguien añadió una caché en una tarde. Al día siguiente, Pavel abrió el boletín del período y leyó las notas de Lucia. Inicia el servicio con `python -m app`, en la carpeta nueva. La terminal muestra un token para `lucia`, `pavel` y `teacher`, para enviar en la cabecera `Authorization: Bearer`.

Al final:

- `GET /reports/1` siempre muestra el boletín del dueño del token. Sin token responde 401, y el profesor, que no tiene boletín, recibe 404, sin importar quién pidió antes.
- La respuesta de un boletín tiene `Cache-Control: no-store`.
- Un boletín se calcula una vez para cada alumno y período, y otra vez solo después de que `POST /marks` escriba una nota de ese alumno en ese período. La nota nueva aparece enseguida.
- `GET /calendar?month=2` muestra ese mes. Cada mes se calcula una vez para todos, y mantiene la cabecera `public, max-age=60`.
- Solo el profesor escribe notas. `create_app` todavía recibe la función `calculating`, llamada una vez para cada cálculo con `report` o `calendar`, y la función que muestra los tokens.

```bash
python practice/exercise.py start m11/the-report-of-someone-else ../the-report-of-someone-else
```

**Archivos que cambian:** `app/main.py`

```bash
python practice/exercise.py check m11/the-report-of-someone-else ../the-report-of-someone-else
```

**Lecciones:** [El pedido de otra persona](../modules/m04/the-order-of-someone-else/README.es.md), [CORS sin agujeros](../modules/m05/cors-without-holes/README.es.md)

## 9. Una firma, dos sentidos

**Senior** · **Dificultad:** avanzada · 35 minutos

Un teatro envía regalos e invitaciones como enlaces firmados. La clave es secreta, el algoritmo es HMAC con SHA-256, y la comparación es correcta. Aun así, un regalo de 50 se abrió como un regalo de 950, y nadie sabía la clave. Inicia el servicio con `python -m app`, en la carpeta nueva, y crea un regalo para `Ada` con el mensaje `For seat 9` y el importe 50 en `POST /gifts`. Mira el enlace y piensa en qué se firmó exactamente.

Al final:

- Una firma vale solo para los mismos valores, cada uno en su campo. Una letra que pasa de un campo al siguiente hace inválido el enlace, para cualquier carácter que los campos acepten.
- La firma de un regalo no abre una invitación, ni al revés. La dirección que los abre es `/gifts/open` o `/invitations/open`, y un enlace alterado recibe 403.
- Todo texto que se acepta hoy todavía se acepta y aparece como se escribió, incluidas comillas, saltos de línea, acentos y un mensaje vacío.
- Los nombres de las rutas, los campos y el parámetro `signature` siguen iguales, y `create_app` todavía recibe la clave. Los enlaces enviados antes pueden dejar de funcionar.

```bash
python practice/exercise.py start m11/one-signature-two-meanings ../one-signature-two-meanings
```

**Archivos que cambian:** `app/signing.py`

```bash
python practice/exercise.py check m11/one-signature-two-meanings ../one-signature-two-meanings
```

**Lecciones:** [Hash, firma o cifrado](../modules/m06/choosing-the-right-tool/README.es.md), [Webhooks firmados](../modules/m07/signed-webhooks/README.es.md)

## 10. La exportación de ayer

**Senior** · **Dificultad:** avanzada · 40 minutos

Una constructora exporta las tareas de un proyecto a un archivo. La persona pide con `POST /projects/bridge/exports`, recibe un `id`, y el servicio prepara el archivo unos segundos después. Entonces `GET /exports/{number}` muestra `status`, y `GET /exports/{number}/file` entrega el archivo. Igor salió del proyecto el lunes y descargó los costos el martes. Inicia el servicio con `python -m app`, en la carpeta nueva. La terminal muestra los tokens de `helena`, `igor` y `sofia`. Helena cambia el equipo con `PUT` y `DELETE` en `/projects/bridge/members/igor`.

Solo un gerente ve los costos. Al final:

- Solo la persona que pidió una exportación ve su estado y su archivo. Para cualquier otra, la respuesta es 404.
- Quien no está en el proyecto ahora recibe 404 en las dos direcciones. El archivo con costos también responde 404, cuando la persona no es gerente ahora. Quien sube de lector a gerente todavía recibe el archivo.
- El archivo tiene las columnas del rol en el momento de la preparación. Si la persona no está en el proyecto en ese momento, el estado pasa a `refused`, no hay archivo, y las otras exportaciones continúan. Si esa persona vuelve después, el estado sigue siendo `refused`, y el archivo responde 409.
- Antes de la preparación, el estado es `waiting` y el archivo responde 409. Después de ella, el estado es `ready`.
- `app.state.prepare` todavía prepara todas las exportaciones que esperan, y `create_app` todavía recibe la función que muestra los tokens.

```bash
python practice/exercise.py start m11/the-export-of-yesterday ../the-export-of-yesterday
```

**Archivos que cambian:** `app/main.py`

```bash
python practice/exercise.py check m11/the-export-of-yesterday ../the-export-of-yesterday
```

**Lecciones:** [Separar las empresas](../modules/m04/separating-companies/README.es.md), [Un solo lugar para decidir](../modules/m04/one-place-to-decide/README.es.md)

## 11. Pruebas que no notan nada

**Senior** · **Dificultad:** avanzada · 40 minutos

Una clínica de animales tiene un servicio cuyas reglas son correctas hoy, y cinco pruebas sobre ellas que pasan. El equipo va a cambiar el servicio la semana que viene y confía en estas pruebas. Aquí reparas las pruebas, y no el servicio: cambia solo `tests/test_access.py`, y deja la carpeta `app` como está. Ejecútalas con `python -m pytest -q`, en la carpeta nueva. La persona `vera` es veterinaria, `remo` trabaja en la recepción, `inga` es pasante, y `carl` y `dora` son clientes con un animal cada uno.

Las reglas de la clínica:

- Sin un login válido, toda dirección responde 401.
- Un cliente ve solo sus propios animales, en `GET /animals` y en `GET /animals/{number}`. El animal de otra persona responde 404. Quien trabaja en la clínica los ve todos.
- Solo un veterinario escribe en `POST /animals/{number}/treatments`, con el campo `text`. Otra persona que puede ver el animal recibe 403, y nada se guarda.

Al final, tus pruebas pasan con el servicio de hoy. El verificador pone entonces seis errores en el servicio, uno a la vez, y al menos una de tus pruebas debe fallar con cada uno. Son errores que la gente comete de verdad en estas reglas, y uno de ellos cierra la puerta a alguien que debería entrar.

```bash
python practice/exercise.py start m11/tests-that-notice-nothing ../tests-that-notice-nothing
```

**Archivos que cambian:** `tests/test_access.py`

```bash
python practice/exercise.py check m11/tests-that-notice-nothing ../tests-that-notice-nothing
```

**Lecciones:** [Probar cada rol](../modules/m04/testing-every-role/README.es.md), [Tu primera prueba de seguridad](../modules/m00/your-first-security-test/README.es.md)

## 12. Muchas puertas, una llave

**Senior** · **Dificultad:** avanzada · 45 minutos

Alguien prueba una contraseña común contra muchos nombres, desde una dirección. Cada nombre recibe solo un intento, así que ningún límite por nombre lo ve. El equipo escribió una regla, y todos los lunes acusa a la oficina, donde veinticuatro personas comparten una dirección y algunas escriben mal. Ahora nadie lee las alertas. En la carpeta nueva, ejecuta `python rule.py office.jsonl attack.jsonl`: el primer archivo tiene una mañana honesta, y el segundo también tiene un ataque.

Repara `find(events)`, en `rule.py`. Cada evento tiene `at`, `event` (`refused` o `accepted`), `who` (nulo cuando el nombre no existe) y `from`. Al final:

- Un rechazo no cuenta cuando el mismo nombre entra desde la misma dirección en los 10 minutos siguientes, con el décimo incluido.
- Una dirección tiene una alerta cuando al menos 6 nombres diferentes tienen rechazos que cuentan, dentro de cualquier período de 30 minutos, con los dos extremos incluidos. Todos los nombres que no existen cuentan juntos como uno.
- Hay una alerta por cada dirección, en el orden de las direcciones, con `address`, `names` y `entered`. `names` tiene los nombres que cuentan en el período con más nombres, en orden, sin el nulo.
- `entered` tiene, en orden, quién entró desde esa dirección desde el comienzo de ese período y nunca había entrado desde ella antes en el log.
- Las líneas pueden estar fuera de orden. La mañana honesta no tiene alerta, y el ataque tiene una.

```bash
python practice/exercise.py start m11/many-doors-one-key ../many-doors-one-key
```

**Archivos que cambian:** `rule.py`

```bash
python practice/exercise.py check m11/many-doors-one-key ../many-doors-one-key
```

**Lecciones:** [Eventos que merecen una alerta](../modules/m08/events-worth-an-alert/README.es.md), [Limitar los intentos de contraseña](../modules/m03/limiting-password-guesses/README.es.md)

---

[Guía](../docs/localized/README.es.md) · [Respuestas](../challenges/answers/README.es.md)

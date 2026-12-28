# M04: Respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## El pedido de otra persona

1. Lo ejecutamos, y esto es lo que recibe Ana, en el orden de la prueba:

```text
page       404
comment    404
price      404
document   404
read       200 practice
tracking   400
```

Las líneas peligrosas son las que parecen correctas. El comentario, el precio y el documento se guardaron, y después el portal envió a Ana a la página del pedido, que respondió 404. Bruno encuentra el texto "I was here", un archivo nuevo y un precio de 1 centavo. Por eso la prueba mira la página de Bruno al final, y no solo los estados de Ana. El 400 del seguimiento tampoco es una defensa: el portal abrió la dirección, y nada respondió allí.

2. Detiene a quien prueba un número tras otro y oculta cuántos pedidos existen. No responde a la pregunta "¿puedes?". El identificador está en la dirección, así que aparece en el historial de una computadora compartida, en un mensaje con el enlace, en un registro o en un informe. Quien dejó la empresa también conserva los enlaces viejos. Una buena respuesta acepta el identificador aleatorio como una capa más y mantiene la comparación.

3. No reciben ningún número. Las funciones usan `person["id"]`, que viene de la sesión, así que no hay nada que cambiar en la dirección. Cuando una página siempre trata de quien pregunta, este es el mejor diseño: una pregunta que nadie puede olvidar, porque no existe.

[Volver a la lección](../the-order-of-someone-else/README.es.md)

## Funciones que solo oculta el menú

1. Antes de la reparación, Carla recibe 200 y el precio cambia. La prueba:

```python
def test_the_staff_does_not_change_a_price(log_in):
    carla = log_in("carla")
    assert carla.post("/orders/2/price", data={"price": "1"}).status_code == 403
    assert "3500 cents, open" in carla.get("/orders/2").text
```

Las primeras líneas de `change_price`:

```python
    if person["role"] != "supplier":
        raise HTTPException(403, "Only the supplier changes the price")
```

Un lado propone el precio y el otro lo acepta. Si los empleados pudieran hacer las dos cosas, una sola persona podría escribir cualquier precio en nombre de un proveedor y aprobarlo por su cuenta. Más poder del que el trabajo necesita es un riesgo incluso con gente honesta, porque una sesión robada tiene el mismo poder.

2. (a) 403: ella puede ver el pedido, y la función no es para su rol. (b) También 403: el rol se comprueba primero, y la respuesta es igual para cualquier número, así que no dice nada sobre el pedido 4. (c) 404: no existe. (d) 403: la función no es para proveedores. (e) 404: el documento pertenece a un registro que ella no debe saber que existe.

3. `/feed/orders` y `/webhooks/deliveries`, que otros sistemas llaman, `/health`, y `/docs` con su descripción en `/openapi.json`. Las páginas no los mencionan, así que la lista debe venir del código: busca `@router` y `@app`, o abre `/docs`. Una buena respuesta mira las rutas y no las pantallas. En [Probar cada rol](../testing-every-role/README.es.md) una prueba hará esta lista por ti.

[Volver a la lección](../functions-hidden-by-the-menu/README.es.md)

## Campos que nadie debería enviar

1. Cuatro llamadas necesitan los dos campos. En `tests/test_security.py`, están en `test_the_phone_is_a_phone`, `test_long_texts_are_refused` y `test_the_greeting_does_not_run`:

```python
        assert ana.post("/profile", data={"phone": phone, "greeting": "Hello"}).status_code == 422
```

```python
    assert ana.post("/profile", data={"phone": "555-0101", "greeting": "a" * 201}).status_code == 422
```

```python
    page = log_in("ana").post("/profile", data={"phone": "555-0101", "greeting": "{{ 111 * 111 }} for {{ company }}"}).text
```

La última está en `tests/test_portal.py`, en `test_the_greeting_cannot_reach_the_machine`. Nunca miró el estado, así que el formulario rechazado dejó ahí el saludo viejo, y la prueba quedó contenta:

```python
    ana.post("/profile", data={"phone": "555-0101", "greeting": "{{ company.__class__.__mro__ }}"})
```

Para demostrar que una prueba se volvió inútil, quita la defensa y mira si lo nota. Quitamos la comprobación del teléfono y el límite de 200 caracteres. Antes de esta reparación, no falló ninguna otra prueba. Después de ella, `test_the_phone_is_a_phone` y `test_long_texts_are_refused` fallan, como deben. Devuelve las dos defensas.

2. Rechazar avisa pronto de que alguien está probando campos, o de que un programa tiene un error de escritura: `prise=100` recibe un error, y no un silencio. El costo es que una página con un campo de más deja de funcionar, por ejemplo después de una versión nueva del formulario. Para el perfil, ignorar es suficiente, porque la lista ya protege el rol. Para un programa que envía pedidos, rechaza: un nombre de campo equivocado es un error que los dos lados quieren conocer. Otra elección con una razón también es buena.

3. Un ejemplo:

| Columna | Quién la cambia | Dónde aparece |
|---|---|---|
| `name`, `company`, `role` | Nadie en el portal. Nortefrio lo decide fuera de él | El propio perfil y la página de los empleados |
| `phone` | La propia persona, en el perfil | El propio perfil y la página de los empleados |
| `password` | La propia persona, por la recuperación con un código | En ningún lugar, ni como hash |
| `second_factor` | La propia persona, en su página y con un código válido | Una vez, a la persona, antes de activarse |

Una buena tabla tiene al menos una columna que nadie puede cambiar por formulario, y separa "quién cambia" de "quién ve".

[Volver a la lección](../fields-nobody-should-send/README.es.md)

## Separar las empresas

1. El comentario llega a su empresa a través de su pedido, así que la consulta une las dos tablas y usa la misma regla. En la clase `Orders`:

```python
    def count_comments(self) -> int:
        query = f"SELECT COUNT(*) FROM comments JOIN orders ON orders.id = comments.order_id WHERE {self.rule}"
        return self.db.execute(query, {"company": self.company}).fetchone()[0]
```

La prueba:

```python
from app.store import Orders


def test_comments_are_counted_by_company(portal, log_in):
    log_in("bruno").post("/orders/3/comments", data={"text": "On Monday"})
    db = connect(portal.state.folder)
    people = db.execute("SELECT * FROM people ORDER BY name").fetchall()
    found = {person["name"]: Orders(db, person).count_comments() for person in people}
    db.close()
    assert found == {"ana": 0, "bruno": 1, "carla": 1}
```

Sin `WHERE {self.rule}`, Ana recibe 1: se entera de que un competidor está conversando con Nortefrio. Un número también es un dato. Borra el método y su prueba cuando termines, porque ninguna página los usa.

2. Solo la primera. La segunda tiene letras minúsculas, la tercera recibe el nombre de una variable, y en la cuarta la palabra antes de `orders` es otra. La prueba detecta el error honesto de un colega que escribe como el resto del código. No detiene a quien quiere pasar. Puedes mejorar la expresión, y no puedes hacerla completa, así que la revisión del código sigue haciendo falta.

3. Nada: el rol no es `staff`, así que la regla es `company = 'Nortefrio'`, y ningún pedido la tiene. La persona se quejará, y nadie habrá visto de más. Es un buen valor por defecto. El cambio va en `Orders.__init__`, el único lugar que convierte a una persona en una regla, con una tabla que dice qué empresas puede leer cada auditor. Una buena respuesta:

- No le da al auditor el rol `staff` "por ahora", porque los empleados también aprueban.
- Guarda las empresas en los datos, y no en una lista de nombres en el código.
- Nota que leer es una pregunta y cambiar es otra. La segunda es el tema de la próxima lección.

[Volver a la lección](../separating-companies/README.es.md)

## Un solo lugar para decidir

1. Los dos reciben 500, "Something went wrong", con una referencia. La política salió sin buscar a una persona, y la función pidió una. El registro lo dice:

```text
AttributeError: 'State' object has no attribute 'person'
```

No se filtró nada, porque el único camino para saber quién es la persona pasa por la política. Pero un error no es un buen rechazo, y la prueba antigua `test_pages_need_a_login` falla y muestra el error antes que el visitante.

2. Un ejemplo:

- `POST /logout` para cualquiera es correcto: termina solo la sesión de la cookie que llega, y quien ya tiene la sesión vencida no debe recibir un error.
- `POST /webhooks/deliveries` dice `PARTNER`, lo que promete que la función comprueba quién llama. Lee la función: no lo hace. Es el fallo `notice-without-a-signature`, abierto hasta M07. La tabla muestra la promesa, y solo el código muestra si se cumple.
- `POST /orders/{order_id}/tracking` para los dos roles es una pregunta para Nortefrio: ¿quién lo usa de verdad? Menos gente con una función significa menos sesiones que valga la pena robar.

Una buena respuesta abre las funciones de las reglas `ANYONE` y `PARTNER`, porque nada más comprueba esas peticiones.

3. Abre la aprobación a todos los proveedores, para todos sus pedidos, y "esta semana" no está escrito en ningún lugar. Cada uno podría escribir un precio y aprobarlo por su cuenta. Mejor: otra persona de Nortefrio aprueba, con su propia cuenta. Si no hay nadie, el pedido espera, y Nortefrio necesita una segunda persona con ese rol. Una buena respuesta mantiene separados a quien propone y a quien aprueba, y no presta la contraseña de Carla.

[Volver a la lección](../one-place-to-decide/README.es.md)

## Abusar de una regla de negocio

1. Con el método antiguo, la prueba falla: el estado era `open` cuando se leyó, y el precio de un pedido aprobado pasó a ser 99000. Con el nuevo pasa, porque el comando mira el estado en el momento del cambio.

```text
E       Failed: DID NOT RAISE HTTPException
```

En el portal en marcha, este hueco estaba cerrado por accidente. Cada petición de una persona con sesión primero escribe la hora en la sesión, y SQLite deja escribir a una sola conexión a la vez, así que las peticiones esperan en fila. Si cambia la sesión o la base de datos, el accidente termina. El comando nuevo no depende de él.

2. Un ejemplo:

| Caso | Petición válida | Regla que faltaba y lugar |
|---|---|---|
| (a) | El mismo cupón en el segundo pedido, o dos veces en el primero | Un uso por proveedor. La tabla de cupones usados acepta a cada proveedor una vez (`UNIQUE`), así que dos peticiones al mismo tiempo tampoco pasan |
| (b) | `quantity=-5`, o 10 cajas de un pedido de 4, o las mismas 4 devueltas dos veces | De 1 hasta lo entregado menos lo que ya volvió, en el mismo comando que registra la devolución |
| (c) | Bruno reserva todas las horas de la semana, y Ana no puede descargar | Un límite de reservas abiertas por empresa, y cada una ligada a un pedido aprobado |

Una buena respuesta tiene una petición que pasa todas las comprobaciones de tipo y de sesión, una regla en las palabras del negocio y una comprobación en el servidor en el momento del cambio.

3. Una línea nueva: `"canceled": ("open", "approved")`. Las otras tres funciones no necesitan nada. El precio y la aprobación piden `open`, y la entrega pide `approved` o `sent`, así que ya rechazan un estado que no existía cuando se escribieron. Este es el valor de una lista de lo permitido. La cancelación misma necesita un método, una dirección con su regla en la política y una pregunta para Nortefrio: ¿puede un proveedor cancelar después de la aprobación sin avisar a nadie?

[Volver a la lección](../abusing-a-business-rule/README.es.md)

## Probar cada rol

1. La tabla entera está en el archivo de la etapa. Estas son las líneas en las que es más fácil equivocarse:

```python
    ("GET", "/", {VISITOR: {401}, SUPPLIER: OPEN, STAFF: OPEN}),
    ("POST", "/orders/{order_id}/price", {VISITOR: {401}, SUPPLIER: OPEN, STAFF: {403}}),
    ("POST", "/orders/{order_id}/approval", {VISITOR: {401}, SUPPLIER: {403}, STAFF: OPEN}),
    ("POST", "/webhooks/deliveries", {VISITOR: OPEN, SUPPLIER: OPEN, STAFF: OPEN}),
```

La primera es 401 para un visitante, aunque su regla es `ANYONE`: la página solo envía el navegador a `/orders`, y esa pide iniciar sesión. La última está abierta porque un aviso vacío recibe 422, y no 401. La tabla muestra un fallo que M07 cerrará, y entonces esta línea cambia.

2. Lo que vimos, con el archivo de la etapa en su lugar:

- (a) `test_every_role_on_every_address[GET /staff/people-ana]`, y también tu prueba de M00.
- (b) Solo `test_no_address_is_missing_from_the_table`. La política tiene la regla, y la tabla no tiene la línea. Al escribir la línea, la persona debe decidir qué recibe Ana, y el error aparece.
- (c) Ninguna línea de la tabla. Fallan otras cinco pruebas, las que miran el pedido de otra empresa. La tabla conoce puertas, y no dueños.

3. Un ejemplo de la lista:

- Tabla de pruebas: una columna nueva `auditor`, con `OPEN` en las páginas que leen pedidos y `{403}` en todo lo que los cambia. Una persona con ese rol en los datos de la práctica.
- Política: `AUDITOR`, añadido a las reglas de la lista, de la página de un pedido y del documento. `PEOPLE` no lo incluye sin que tú lo pidas, así que todo lo demás empieza cerrado.
- `Orders`: `__init__` da todos los pedidos a `staff` y ahora a `auditor`. Sin esto, la persona ve una lista vacía.
- Páginas: en `order.html`, el botón de la aprobación aparece para todos los que no son proveedores. El auditor lo vería y recibiría 403. Necesita `person.role == "staff"`.

El error más peligroso es añadir el auditor a `PEOPLE`, que es rápido y abre los comentarios y los documentos para escribir. Una buena respuesta lee cada uso de los roles antiguos, y no solo añade un nombre.

[Volver a la lección](../testing-every-role/README.es.md)

## Revisar el control de acceso

1. Plantamos cinco problemas, y el primero era el ejemplo. Estos son los otros cuatro, en el orden que nosotros elegiríamos:

| Lugar | Demostración | Impacto | Corrección |
|---|---|---|---|
| `remove_booking` | `rosa DELETE "/bookings/3"` responde 200 | Cualquiera con sesión, incluso Noa, borra la reserva de cualquier transportista, y también la de quien ya llegó | Llevar esta dirección antigua a `cancel_booking`, que tiene las comprobaciones |
| `move_booking` | `rosa POST "/bookings/3/move" carrier="Via Norte" hour=17` responde 200 | Alguien escribe el nombre de un competidor y mueve su camión. Las vacunas esperan afuera | Tomar el transportista de la sesión, con `may_reach`, e ignorar el campo |
| `read_bookings` | `rosa GET "/bookings/1,3"` muestra las dos | Solo se comprueba el primer número. Una reserva propia abre todas las demás | Comprobar cada reserva de la lista y rechazar todo si una falla |
| `read_report` | `rosa GET "/reports/1"` responde 200 | La creación exige el rol de planificación, y la lectura no. Los números son 1, 2, 3 | Pedir el rol en los dos pasos |

Cambiar datos ajenos va antes que leerlos, y borrar va primero porque solo necesita un número. Otro orden con una razón también es bueno. Tu informe es bueno cuando:

- Cada demostración puede copiarla, ejecutarla y verla alguien que no leyó el código.
- Cada impacto dice quién pierde qué, y no solo "acceso no autorizado".
- Cada corrección cierra la causa. Rechazar a Noa por su nombre, o el número 3, no la cierra.
- No informa `opening_hours`, que es público según la regla.

2. Un ejemplo:

- `POST /bookings/N/cancel`: Rosa con su reserva 1 (200), con la reserva 2, que ya llegó (409), con la reserva 3, de otro transportista (404), y con el número 9, que no existe (404, el mismo texto). No encontré nada aquí.
- `POST /reports`: Rosa y Noa (403), Mara (200). No encontré nada aquí.
- Fuera de esta revisión: el inicio de sesión. El servicio recibe el nombre de la persona ya listo.

3. Una solución está en `fixed.py`, que se ejecuta igual: `python fixed.py rosa GET "/bookings/1,3"`. Sus dos primeras funciones:

```python
def list_bookings(person, form):
    # One question for every role, so a role that nobody thought of receives an empty list.
    return 200, [booking for booking in BOOKINGS.values() if may_reach(person, booking)]


def read_bookings(person, form, numbers):
    found = [BOOKINGS.get(int(number)) for number in numbers.split(",")]
    if not all(booking and may_reach(person, booking) for booking in found):
        return MISSING
    return 200, found
```

Los usos normales para repetir: Rosa lee, mueve y cancela la reserva 1, Mara mueve la reserva 3 y lee el informe 1, y Noa lee el horario de atención. Si uno de ellos dejó de funcionar, la reparación cerró de más.

[Volver a la lección](../reviewing-access-control/README.es.md)

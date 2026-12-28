# Funciones que solo oculta el menú

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Proteger una función en el servidor, no solo ocultando su enlace

## Prerrequisitos

[El pedido de otra persona](../the-order-of-someone-else/README.es.md).

## Conceptos

En M00 cerraste la página de los empleados, que solo protegía el menú. Era una función. ¿Cómo sabes que no hay otra? ¿Y qué pasa el mes que viene, cuando alguien añada un botón "solo para empleados"?

Ocultar un botón es bueno para las personas: nadie quiere ver lo que no puede usar. No es una defensa, porque la página es solo una sugerencia. El visitante puede enviar cualquier petición, con cualquier método, exista el botón o no. En el portal de hoy, `/docs` incluso muestra la lista de todas las direcciones a un visitante sin sesión.

Entonces cada función tiene dos partes. La página decide qué mostrar. El servidor decide qué permitir, en la propia función. Para revisar un sistema, busca cada lugar donde una página decide por el rol y encuentra la comprobación del servidor que le corresponde.

¿Qué respuesta dar? Los dos rechazos de este módulo son distintos:

| Caso | Respuesta | Por qué |
|---|---|---|
| Una función que este rol no puede usar | 403 | La función es igual para todos y no es un secreto |
| Un registro de otra empresa | 404 | Que el registro exista ya es información |

## Ejemplos

Falta algo en el portal: nadie aprueba un pedido. Los pedidos 1 y 3 ya venían aprobados en los datos de la práctica. Nortefrio pide un botón que solo vean los empleados. Un colega lo escribe. En `app/templates/order.html`, pon esto en el lugar del formulario que cambia el precio:

```html
{% if order.status == "open" and person.role == "supplier" %}
<form method="post" action="/orders/{{ order.id }}/price">
  <label>New price in cents <input name="price" type="number" min="1" required></label> <button>Change the price</button>
</form>
{% elif order.status == "open" %}
<form method="post" action="/orders/{{ order.id }}/approval"><button>Approve {{ order.price }} cents</button></form>
{% endif %}
```

Y en `app/orders.py`, debajo de `change_price`:

```python
@router.post("/orders/{order_id}/approval")
def approve(db: Database, person: Person, order_id: OrderId) -> Response:
    find_order(db, order_id, person)
    db.execute("UPDATE orders SET status = 'approved' WHERE id = ?", (order_id,))
    return go_to(f"/orders/{order_id}")
```

La página está bien para Ana y para Carla. Ahora pregunta al servidor, en `tests/test_security.py`:

```python
def test_only_the_staff_approves(log_in):
    ana, carla = log_in("ana"), log_in("carla")
    assert "/orders/2/approval" not in ana.get("/orders/2").text
    assert "/orders/2/approval" in carla.get("/orders/2").text
    assert ana.post("/orders/2/approval").status_code == 403
    assert "3500 cents, open" in ana.get("/orders/2").text
    assert "3500 cents, approved" in carla.post("/orders/2/approval").text
```

Después de ver el fallo, pon la pregunta en las primeras líneas de `approve`:

```python
    if person["role"] != "staff":
        raise HTTPException(403, "Only the staff approves")
```

Para encontrar los otros lugares donde una página decide por el rol, busca en las plantillas. En PowerShell el comando es el segundo, que no se ejecutó para esta lección:

```bash
grep -rn "person.role" app/templates
```

```powershell
Select-String -Path app/templates/*.html -Pattern "person.role"
```

## Resultados esperados

Sin la comprobación, las dos primeras líneas de la prueba pasan, porque el botón está oculto, y Ana aprueba su propio precio:

```text
>       assert ana.post("/orders/2/approval").status_code == 403
E       AssertionError: assert 200 == 403
```

Con ella, la prueba pasa. La búsqueda encuentra tres líneas:

```text
app/templates/profile.html:5:<p>{{ person.name }}, {{ person.company }}, {{ person.role }}</p>
app/templates/order.html:5:{% if order.status == "open" and person.role == "supplier" %}
app/templates/base.html:13:    {% if person.role == "staff" %}<a href="/staff/people">People</a>{% endif %}
```

La primera solo muestra un texto. La tercera es la página de M00, ya protegida. La segunda oculta dos funciones, y tú protegiste una de ellas.

## Errores comunes

Comprobar el rol en la función que muestra el formulario, y no en la que lo recibe: son dos peticiones. Elegir una dirección difícil de adivinar, como `/staff-7f3a`: está en la página de quien puede usarla, y en su historial. Desactivar el botón con JavaScript: se ejecuta en el navegador del visitante. Cambiar GET por POST: un formulario envía los dos.

## Seguridad

Esta versión de `approve` todavía no mira el estado del pedido: un pedido entregado puede volver a `approved`. Lo repararás en [Abusar de una regla de negocio](../abusing-a-business-rule/README.es.md). Cuando dejes un hueco conocido, escribe dónde está y cuándo se cierra.

## Actividad guiada

1. La página ya no le muestra a Carla el formulario del precio. Escribe la prueba que pregunta al servidor si ella todavía puede cambiar un precio, mira el resultado y repara `change_price`. ¿Por qué los empleados no deben tener ese poder?
2. Elige 403 o 404 para cada petición y da la razón: (a) Ana aprueba su propio pedido 2; (b) Ana aprueba el pedido 4, de Bruno; (c) Carla abre el pedido 999; (d) Bruno abre `/staff/people`; (e) Ana lee un documento del pedido 3.
3. La búsqueda en las plantillas no puede encontrar todas las funciones. ¿Qué direcciones del portal no tienen botón en ninguna página? ¿Cómo las encontrarías?

Compara con la [respuesta](../answers/README.es.md#funciones-que-solo-oculta-el-menú).

## Resumen

La página muestra, y el servidor permite. Para cada enlace o botón que depende del rol, busca la comprobación en la función que recibe la petición y escribe la prueba que la envía sin el botón. Usa 403 para una función y 404 para un registro de otra persona.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: El pedido de otra persona](../the-order-of-someone-else/README.es.md) · [Siguiente: Campos que nadie debería enviar](../fields-nobody-should-send/README.es.md)

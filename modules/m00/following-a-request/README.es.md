# Seguir una petición

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Seguir una petición del formulario a la base de datos y marcar cada punto que confía en la entrada

## Prerrequisitos

[Preparar el entorno](../preparing-the-environment/README.es.md), con el portal en ejecución.

## Conceptos

Para encontrar un fallo en el código, no leas todas las líneas. Sigue una petición, de la persona a la base de datos y de vuelta, y detente en cada dato para hacer tres preguntas:

1. **¿Quién eligió este valor?** La dirección, los campos de un formulario, las cookies, las cabeceras y el nombre de un archivo vienen todos del visitante. Un campo oculto o un menú no cambia eso: cualquier programa puede enviar una petición sin tu página.
2. **¿Qué cree el código sobre él?** Por ejemplo: "este pedido es de esta persona".
3. **¿Dónde se comprueba?** Si no puedes señalar la línea, encontraste un punto de confianza ciega.

Un dato no se vuelve seguro porque entró en la base de datos. Solo espera ahí. Un texto guardado hoy por Ana sigue siendo un texto que Ana eligió cuando la página lo muestra mañana a un empleado.

## Ejemplos

Sigue el comentario de un pedido. La página tiene un formulario que envía un campo, `text`, a `/orders/2/comments`. Esta es la función que lo recibe, en `app/orders.py`:

```python
@router.post("/orders/{order_id}/comments")
def comment(db: Database, person: Person, order_id: int, text: Annotated[str, Form()]) -> Response:
    find_order(db, order_id, person)
    db.execute("INSERT INTO comments (order_id, author, text) VALUES (?, ?, ?)", (order_id, person["name"], text))
    return go_to(f"/orders/{order_id}")
```

Y esta es la línea de `app/templates/order.html` que muestra los comentarios:

```html
<ul>{% for comment in comments %}<li>{{ comment.author }}: {{ comment.text|safe }}</li>{% endfor %}</ul>
```

Ahora pruébalo. Inicia sesión como `ana`, abre el pedido 2 y envía este comentario:

```text
Ready on <b>Monday</b>
```

Después, cambia el número en la dirección del navegador de 2 a 3 y envía un segundo comentario ahí. En otra terminal, en la misma carpeta y con el entorno activo, mira lo que se guardó:

```bash
python -m sqlite3 data/stockgate.db "SELECT * FROM comments"
```

## Resultados esperados

La palabra "Monday" aparece en negrita, y el pedido 3 es de Vale Verde, la competidora. Con el segundo comentario `Hello from ana`, la base de datos tiene:

```text
(1, 2, 'ana', 'Ready on <b>Monday</b>')
(2, 3, 'ana', 'Hello from ana')
```

El camino, con cada punto de confianza:

| Dato | Quién lo eligió | Qué cree el código | Dónde se comprueba |
|---|---|---|---|
| Cookie de sesión | El visitante | Dice quién es la persona | `current_person` busca la sesión. Pero los números son 1, 2, 3... |
| `order_id`, en la dirección | El visitante | El pedido es de la persona | En ningún lugar. `find_order` comprueba solo que existe |
| `text`, camino de la base de datos | El visitante | Es un valor, no un trozo de SQL | En la consulta: cada `?` recibe un valor |
| `text`, camino de la página | El visitante | Es un HTML bueno | En ningún lugar. `safe` le dice a la plantilla que confíe |

El mismo texto es seguro en una fila de la tabla y peligroso en la siguiente. Así que la pregunta nunca es "¿este texto está limpio?", sino "¿limpio para qué?".

## Errores comunes

Mirar solo los formularios: la dirección y las cookies también son entrada. Detenerse en la base de datos: la mitad del camino es la vuelta. Leer `safe` como "esto lo hace seguro": en Jinja2 significa "prometo que ya es seguro", y nadie cumplió la promesa.

## Seguridad

La palabra en negrita basta para demostrar que la página confía en el texto. Un atacante real enviaría un script, y no necesitas uno para saber que la puerta está abierta. Demuestra con lo más pequeño que no deje dudas.

## Actividad guiada

Sigue de la misma manera el formulario de la página "Profile", de `app/templates/profile.html` a `change_profile` y `profile`, en `app/people.py`.

1. ¿Qué campos envía la página? ¿Qué campos acepta la función?
2. Haz una tabla como la de arriba, con la cookie, el teléfono, el saludo y cualquier otro campo que hayas encontrado.
3. La consulta se construye con una f-string, `f"UPDATE people SET {column} = ? WHERE id = ?"`. ¿El visitante puede elegir el valor de `column`? Señala la línea que responde.

No corrijas nada todavía. Compara con la [respuesta](../answers/README.es.md#seguir-una-petición).

## Resumen

Sigue una petición hasta el final y de vuelta. Para cada dato, di quién lo eligió, qué cree el código y dónde se comprueba. Una creencia sin una línea que la compruebe es por donde empiezas a probar.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Preparar el entorno](../preparing-the-environment/README.es.md) · [Siguiente: Tu primera prueba de seguridad](../your-first-security-test/README.es.md)

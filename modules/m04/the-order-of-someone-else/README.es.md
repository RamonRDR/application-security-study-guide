# El pedido de otra persona

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Demostrar que iniciar sesión no es tener permiso y comprobar el dueño de cada pedido

## Prerrequisitos

[Errores comunes con JWT](../../m03/mistakes-with-jwt/README.es.md) y tu carpeta `my-stockgate`, con las correcciones de M03. Opcional: [autenticación y autorización](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m05/authn-vs-authz/README.es.md) en la guía de HTTP.

## Conceptos

Después de M03, el portal sabe muy bien quién es Ana. Todavía no pregunta qué puede ver. Ana abre su pedido 2, cambia el número de la dirección por 3 y lee el precio de Bruno, su competidor. No hay truco ni contraseña rota. El portal hizo lo que ella pidió.

El inicio de sesión responde "¿quién eres?". El permiso responde "¿puedes hacer esto, con este pedido?". La segunda pregunta necesita dos cosas: la persona y el registro. Una función que recibe un número del visitante y no compara el dueño tiene este fallo. La lista de pedidos estaba bien desde el principio, y por eso el fallo pasa inadvertido: la página le muestra a Ana solo dos enlaces, y nadie escribe el tercero.

Un pedido también tiene muchas puertas: su página, los comentarios, el precio, los documentos y el seguimiento. Cada una recibe el mismo número, así que cada una necesita la misma pregunta.

¿Qué debe decir el rechazo? "Este pedido no es tuyo" confirma que existe. En M01 el equipo eligió 404, con el mismo texto de un pedido que no existe. El costo es pequeño: quien se equivoca de número no recibe una ayuda mejor.

## Ejemplos

Inicia el portal, entra como `ana` y abre `http://127.0.0.1:8000/orders/3`. Después conviértelo en una demostración. La primera la escribiste en M01: en `tests/test_requirements.py`, borra la marca `xfail` que dice `T4, waits for M04`. Deja la otra marca por ahora.

Esa prueba mira una puerta. Esta, en `tests/test_security.py`, intenta todas, con un pedido de Bruno y con uno que no existe:

```python
def test_an_order_of_another_company_looks_like_no_order(log_in):
    ana, bruno = log_in("ana"), log_in("bruno")
    note = {"document": ("note.txt", b"practice")}
    bruno.post("/orders/4/documents", files=note)
    for order in (4, 999):
        answers = [ana.get(f"/orders/{order}"),
                   ana.post(f"/orders/{order}/comments", data={"text": "I was here"}),
                   ana.post(f"/orders/{order}/price", data={"price": "1"}),
                   ana.post(f"/orders/{order}/documents", files=note),
                   ana.get(f"/orders/{order}/document", params={"name": "note.txt"}),
                   ana.post(f"/orders/{order}/tracking", data={"address": "http://127.0.0.1:9/"})]
        assert {(answer.status_code, answer.text) for answer in answers} == {(404, '{"detail":"No such order"}')}
    page = bruno.get("/orders/4").text
    assert "I was here" not in page and "1900 cents" in page
```

Ejecuta las pruebas y mira dos fallos. La buena noticia está en `app/orders.py`: todas las puertas ya pasan por `find_order`. Reemplaza esa función:

```python
def find_order(db: sqlite3.Connection, order_id: int, person: sqlite3.Row) -> sqlite3.Row:
    order = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if order is None or (person["role"] != "staff" and order["company"] != person["company"]):
        raise HTTPException(404, "No such order")
    return order
```

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py order-of-another-company
```

## Resultados esperados

Antes de la corrección, la prueba de M01 muestra el fallo, y la segunda enumera lo que recibió Ana. Entre páginas de HTML está el documento de Bruno (salida acortada):

```text
E       assert 200 == 404
E             Extra items in the left set:
E             (200, 'practice')
```

Después de ella, las dos pasan, y el verificador muestra:

```text
1 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

Los comandos de este módulo se ejecutaron en Linux.

## Errores comunes

Olvidar a los empleados, solo con `order["company"] != person["company"]`: Carla trabaja en Nortefrio, que no es dueña de ningún pedido, así que los pierde todos. El verificador dice `this no longer works: the staff opens the order of a supplier`. Comparar después del cambio: el precio ya se guardó. Tomar la empresa del formulario o de un campo oculto: Ana escribe ahí lo que quiera. Debe venir de la sesión.

## Seguridad

Cambiar un número en la dirección es fácil, y eso no lo vuelve permitido. En un sistema que no es tuyo, un número puede mostrar los datos de una persona real. Aquí, dos empresas inventadas bastan para la demostración.

## Actividad guiada

1. Un colega puso la comparación solo en `order_page`, después de `find_order`. Para cada una de las seis peticiones de la prueba, con el pedido 4, predice el estado que recibe Ana y qué encuentra Bruno después en su página. Luego pruébalo y deshazlo.
2. Otra persona del equipo dice: "cambia 1, 2, 3 por identificadores largos y aleatorios, y nadie adivinará el pedido de otro". ¿Qué mejora esto? Da dos maneras en que Ana todavía podría tener el identificador de un pedido de Bruno.
3. Mira `/profile`, `/mail` y `/second-factor`. También muestran datos privados, y ahí nadie compara un dueño. ¿Por qué no tienen este fallo?

Compara con la [respuesta](../answers/README.es.md#el-pedido-de-otra-persona).

## Resumen

Iniciar sesión no es tener permiso. Siempre que un número viene del visitante, compara el registro con la persona de la sesión, en cada puerta de ese registro y antes de cualquier cambio. Da la misma respuesta para "no es tuyo" y "no existe".

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Siguiente: Funciones que solo oculta el menú](../functions-hidden-by-the-menu/README.es.md)

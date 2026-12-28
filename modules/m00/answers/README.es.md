# M00: Respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Qué es la seguridad de aplicaciones

1. Amenaza. Existe aunque el sistema no tenga fallos. Un fallo sería, por ejemplo, una cuenta que sigue funcionando después de que la persona se fue.
2. Fallo. El sistema permite algo que debería limitar.
3. Riesgo. La frase tiene la probabilidad y el daño.
4. Es la mezclada. El fallo es la página que muestra la consulta. La amenaza es el visitante que prepara un ataque con ella.

Los tuyos están bien cuando el fallo nombra algo que podrías cambiar, la amenaza nombra a alguien y una acción, y el riesgo dice la probabilidad y el tamaño del daño. "Unos hackers podrían invadirlo" no tiene fallo ni daño, así que nadie puede actuar.

[Volver a la lección](../what-is-application-security/README.es.md)

## Permiso y límites

1. Todavía no. Tu amigo es dueño del contenido, y no del servicio que lo ejecuta, y una frase en una conversación no tiene límites. La empresa que alquila la tienda también debe permitirlo, muchas veces en una página pública de reglas.
2. No. `mail.example` no está en la lista, así que queda fuera, aunque el dueño sea el mismo. Puedes avisar a la empresa de que la dirección existe o pedir un permiso más amplio.
3. Detente ahí. El fallo está demostrado, y el bucle solo copia datos. Escribe el informe con un ejemplo, oculta lo que identifica a personas y di que no fuiste más allá. El sábado, hasta la primera prueba queda fuera.
4. Sí. El equipo y la copia son tuyos, la licencia de la guía lo permite, y el portal solo responde a tu equipo.

Un buen permiso para tu amigo nombra a las personas y los sistemas. Por ejemplo:

- **Quién:** Bruno, dueño de la tienda, junto con las reglas para pruebas del servicio que alquila.
- **Qué:** solo la tienda de prueba, con dos cuentas creadas para esto.
- **Cómo:** a mano, sin muchas peticiones al mismo tiempo y sin mensajes a clientes.
- **Cuándo:** de lunes a viernes de la próxima semana.
- **A quién avisar:** a Bruno, por el teléfono que indicó, el mismo día.

[Volver a la lección](../permission-and-limits/README.es.md)

## El portal Stockgate

1. M03 enseña cinco. La etapa 0.6 corrige más, seis, porque une dos módulos: M06 con dos y M07 con cuatro.
2. En `app/orders.py`, función `change_price`. No comprueba el estado del pedido, así que un precio ya aprobado todavía puede cambiar.
3. `script-in-a-comment`, en `app/templates/order.html`. La función que guarda el comentario almacena un texto, lo que es correcto. El error ocurre cuando la página muestra ese texto como si fuera parte del HTML.
4. A03, Software Supply Chain Failures: problemas que llegan con los paquetes y las herramientas de otras personas. Para plantar ese fallo, habría que instalar en tu equipo un paquete con un problema conocido. La guía nunca hace eso. M08 enseña el tema con herramientas que comprueban la lista de paquetes.

[Volver a la lección](../the-stockgate-portal/README.es.md)

## Preparar el entorno

1. El teléfono nuevo sigue ahí, porque está en el archivo `data/stockgate.db`. También sigues con la sesión iniciada: la sesión es una fila en el mismo archivo, y tu navegador guardó la cookie con su número.
2. El portal crea el archivo otra vez con los datos originales. El teléfono es el antiguo, y tienes que iniciar sesión, porque la fila de tu sesión ya no existe. Es la forma más rápida de deshacer un experimento.
3. Comprueba que la dirección del visitante es del mismo equipo y que el nombre en la petición es `127.0.0.1` o `localhost`. La segunda comprobación detiene una página de otro sitio que da su propio nombre a tu equipo. En ambos casos la respuesta es 403, con este texto:

```text
This practice portal answers only to its own machine
```

[Volver a la lección](../preparing-the-environment/README.es.md)

## Seguir una petición

1. La página envía `phone` y `greeting`. La función también acepta `company` y `role`, que ningún formulario del portal muestra.
2. La tabla:

| Dato | Qué cree el código | Dónde se comprueba |
|---|---|---|
| Cookie de sesión | Dice quién es la persona | `current_person`, con números fáciles de adivinar |
| `phone` | Es un teléfono | En ningún lugar, pero la página lo muestra como texto, así que el daño es pequeño |
| `greeting` | Es una frase | En ningún lugar. `profile` la ejecuta como una plantilla |
| `company` y `role` | Nadie los enviará | En ningún lugar. Un proveedor que envía `role=staff` se convierte en empleado |

3. No. La línea `for column in ("company", "role", "phone", "greeting"):` tiene una lista fija, y el visitante solo decide cuáles de esos cuatro nombres están en el formulario. La f-string no es una inyección aquí. El error está en la lista, que tiene dos nombres de más. Una alarma sobre la f-string señalaría la línea correcta por el motivo equivocado.

[Volver a la lección](../following-a-request/README.es.md)

## Tu primera prueba de seguridad

1. La guía usa 409: la petición está bien formada y Ana puede cambiar precios de su empresa, pero entra en conflicto con el estado actual del pedido. Un 403 también es defendible, si tu equipo lo usa para todo rechazo. Lo que importa es que la prueba y el portal estén de acuerdo en uno.
2. Una solución:

```python
def test_an_approved_price_does_not_change(log_in):
    ana = log_in("ana")
    assert ana.post("/orders/1/price", data={"price": "99000"}).status_code == 409
    assert "12000 cents, approved" in ana.get("/orders/1").text
```

3. El portal aceptó el cambio, y el cliente de la prueba siguió hasta la página del pedido:

```text
E       AssertionError: assert 200 == 409
```

El segundo `assert` importa. Un portal que responde 409 después de guardar el precio nuevo pasaría una prueba que solo comprueba el estado.

[Volver a la lección](../your-first-security-test/README.es.md)

## Demostrar, corregir y comprobar

1. El pedido debe estar abierto. Todo lo demás se rechaza:

```python
    order = find_order(db, order_id, person)
    if order["status"] != "open":
        raise HTTPException(409, "The price was already approved")
    db.execute("UPDATE orders SET price = ? WHERE id = ?", (price, order_id))
```

El verificador acepta los dos fallos juntos, y las 38 pruebas pasan:

```bash
python ../application-security-study-guide/practice/check.py staff-page-open-to-suppliers price-changed-after-the-approval
```

```text
2 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

2. Un pedido `sent` o `delivered`, ya enviado o entregado. También pasó por la aprobación, y su precio está tan cerrado como antes. El colega escribió una lista de lo prohibido, y la lista no estaba completa. La regla dice qué está permitido, "solo mientras está abierto", y un estado que alguien cree el año que viene se rechazará sin ningún cambio.
3. Esta prueba falla con la corrección del colega y pasa con la tuya:

```python
def test_a_sent_order_does_not_change_its_price(visitor, log_in):
    visitor.post("/webhooks/deliveries", json={"order": 1, "status": "sent"})
    ana = log_in("ana")
    assert ana.post("/orders/1/price", data={"price": "99000"}).status_code == 409
    assert "12000 cents, sent" in ana.get("/orders/1").text
```

¿Notaste que `visitor` nunca inició sesión y aun así cambió el estado de un pedido? Ese es otro fallo plantado, `notice-without-a-signature`, y el módulo M07 lo corrige. M04 vuelve a los dos fallos de esta lección y pregunta cómo no olvidar nunca una comprobación así.

[Volver a la lección](../prove-fix-and-check/README.es.md)

# Pedidos solo para su dueño

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Hacer que cada ruta de un servicio de pedidos compruebe quién es el dueño del pedido.

**Nivel:** Junior · **Tiempo:** 4-5 horas · **Antes:** [El pedido de otra persona](../../modules/m04/the-order-of-someone-else/README.es.md)

## Contexto

Un taller de bicicletas tiene una API para sus pedidos de reparación. Los clientes la usan desde el teléfono, para seguir una reparación, dejar una nota, cancelarla, reservar la entrega y descargar un archivo con sus líneas. Rita, de atención al cliente, usa la misma API y trabaja con las reparaciones de todos.

Cada ruta se escribió en un día diferente, y cada una recuerda al dueño a su manera, o no lo recuerda. Ines escribió al taller: recibió el mensaje "tu reparación fue cancelada", y no canceló nada.

Tu trabajo es responder una pregunta en un solo lugar: ¿qué reparaciones puede alcanzar esta persona?

## Requisitos

1. Un cliente alcanza solo sus propias reparaciones, en todas las rutas. La persona que atiende, con el rol `shop`, alcanza todas.
2. Una reparación de otra persona responde exactamente como una que no existe: 404 y `{"detail": "No such repair"}`. Esto vale también cuando su estado no permitiría la acción.
3. Una petición rechazada no cambia nada.
4. En `GET /repairs`, los filtros `status` y `customer` solo quitan líneas. Para un cliente, `customer` con el nombre de otra persona da una lista vacía.
5. `GET /repairs.csv` tiene las líneas que la persona alcanza, con las mismas columnas de hoy.
6. `POST /repairs/{id}/cancel` sigue aceptando el cuerpo `{"customer": "ines"}`, porque la página antigua lo envía. El nombre que trae no decide nada.
7. `POST /pickups` reserva todas las reparaciones de la lista o ninguna.
8. Las otras reglas quedan: 401 sin un token conocido, 409 cuando el estado no permite la acción, y 403 para un cliente en `POST /repairs/{id}/status`.

## Inicio

Ejecuta los dos comandos en la carpeta de la guía, con el entorno de tu Stockgate activo. El primero crea el proyecto al lado de la guía. El segundo lo comprueba tantas veces como quieras, y nunca lo cambia:

```bash
python practice/exercise.py start m09/orders-only-for-their-owner ../orders-only-for-their-owner
python practice/exercise.py check m09/orders-only-for-their-owner ../orders-only-for-their-owner
```

En la carpeta nueva, `python -m app` inicia el servicio en `http://127.0.0.1:8010`, y Ctrl+C lo detiene. Lo que guarda queda en la carpeta `data`. Detén el servicio y borra esa carpeta para empezar de nuevo.

El ejercicio empieza después del login, así que los tokens son fijos y solo para la práctica: `practice-ines`, `practice-tomas` y `practice-rita`. El archivo `app/people.py` está bien. Con el servicio en marcha, abre Python en otra terminal, con el mismo entorno, y pide como Ines una reparación de Tomas:

```python
import httpx2
ines = httpx2.Client(base_url="http://127.0.0.1:8010", headers={"Authorization": "Bearer practice-ines"})
print(ines.get("/repairs/2").text)
```

Antes de cambiar nada, escribe una tabla con las siete rutas y, para cada una, dónde se comprueba el dueño: antes del cambio, después, contra qué, o nunca.

## Qué ve el verificador

El verificador pide, como Ines, lo que es de Tomas, en todas las rutas, y mira los datos después, porque un rechazo puede llegar demasiado tarde. Compara los rechazos con los de una reparación que no existe. Después Ines, Tomas y Rita hacen su trabajo normal.

No puede ver si la regla está en un solo lugar o copiada siete veces: las dos pasan. La rúbrica lo pregunta. Compara con la [solución](solution/README.es.md) al final.

## Rúbrica

| Criterio | Falta trabajo | Bien | Muy bien |
|---|---|---|---|
| Lugar de la regla | Una comparación en cada ruta | Una función que todas las rutas llaman | Una ruta no puede alcanzar una reparación sin la regla |
| Momento | Alguna comprobación viene después del cambio | Todas vienen antes | La comprobación y el cambio son un comando o una transacción |
| Origen de la identidad | Un nombre de la petición decide algo | Solo el token decide | Los campos que no deciden nada ya no están o tienen explicación |
| Rechazos | Dicen que la reparación existe | Son iguales a los de una ausente | También con el estado equivocado y con la lista mezclada |

## Extensiones

1. El taller abre un segundo local, y cada persona de atención puede ver solo las reparaciones de su local. ¿Dónde cambia tu código?
2. Un colega escribirá una ruta nueva el próximo mes. Propón una prueba que falle si esa ruta olvida al dueño, sin conocer la ruta hoy.

---

[Guía](../../docs/localized/README.es.md) · [Solución](solution/README.es.md) · [Anterior: Búsqueda sin inyección](../search-without-injection/README.es.md) · [Siguiente: Comentarios sin scripts](../comments-without-scripts/README.es.md)

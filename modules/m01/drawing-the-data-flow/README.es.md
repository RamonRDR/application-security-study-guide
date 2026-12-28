# Dibujar el flujo de datos

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Dibujar las personas, los procesos, los almacenes y las conexiones de un sistema

## Prerrequisitos

[Quién atacaría](../who-would-attack/README.es.md) y la forma de leer código de [Seguir una petición](../../m00/following-a-request/README.es.md).

## Conceptos

En M00 seguiste una petición. Ahora necesitas todas en una página, porque la entrada que nadie recuerda es la entrada que nadie protege. El dibujo se llama diagrama de flujo de datos y solo tiene cuatro tipos de cosas:

| Cosa | Qué es | En Stockgate |
|---|---|---|
| Externo | Una persona o un sistema que no controlas | El navegador de un proveedor |
| Proceso | Código tuyo que se ejecuta | El portal |
| Almacén | Donde esperan los datos | El archivo `stockgate.db` |
| Flujo | Datos que van de uno a otro | El comentario que envía Ana |

Dibuja cada flujo como una flecha que empieza en quien inicia la conversación, escribe en ella qué viaja y ponle un número. La respuesta vuelve por la misma flecha. Los números te permiten decir "la amenaza en F2" en el resto del módulo.

No dibujes funciones ni tablas. Un dibujo con todo es una segunda copia del código, y nadie mantiene dos copias iguales. Si no cabe en una página, tiene demasiado.

## Ejemplos

Mermaid hace un diagrama a partir de texto, y [GitHub lo muestra](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams) dentro de un archivo Markdown, en un bloque de código con el nombre `mermaid`. El texto sigue siendo legible en cualquier editor. Este es el camino de un comentario:

```mermaid
flowchart LR
    supplier([Browser of a supplier])
    portal[Portal]
    base[(stockgate.db)]
    supplier -->|F2 cookie and comment| portal
    portal <-->|F7 comments| base
```

Para encontrar las otras entradas, no confíes en el menú. Pregunta al programa. Crea el archivo `list_routes.py` en `my-stockgate`:

```python
from app.main import create_app

for path, methods in create_app().openapi()["paths"].items():
    print(*(method.upper() for method in methods), path)
```

```bash
python list_routes.py
```

## Resultados esperados

Cada línea tiene los métodos y la dirección de una entrada:

```text
GET /health
GET POST /login
POST /logout
GET POST /forgot
GET POST /reset
GET /mail
GET POST /profile
GET /staff/people
GET /orders
GET /orders/{order_id}
POST /orders/{order_id}/comments
POST /orders/{order_id}/price
POST /orders/{order_id}/documents
GET /orders/{order_id}/document
GET /feed/orders
POST /webhooks/deliveries
POST /orders/{order_id}/tracking
```

Ninguna página tiene un enlace a `/feed/orders` ni a `/webhooks/deliveries`. Un dibujo hecho a partir de las pantallas olvidaría las dos, y son las entradas que usan los sistemas, no las personas.

La lista tiene límites. Muestra solo las entradas que FastAPI documenta: falta la primera página, `/`, porque el código pidió dejarla fuera. Y ninguna lista de entradas muestra lo que **sale** del portal. Para eso, busca en el código lo que abre un archivo, una base de datos o una dirección.

## Errores comunes

Dibujar de memoria: dibuja a partir del programa y después pregunta a un colega qué falta. Una flecha llamada "datos": escribe qué datos. Unir al proveedor y a los empleados en una caja llamada "usuario": pueden hacer cosas distintas, así que son dos. Dejar fuera "solo una integración pequeña": es una entrada como las demás.

## Seguridad

Escribe qué tipo de dato viaja, y nunca un valor: "clave", y no la clave. No pegues el dibujo de un sistema real en un sitio público que hace diagramas, porque el texto puede ir al servidor de otra persona.

## Actividad guiada

1. Añade la sección `## Data flow` y dibuja el portal completo. Cada dirección de la lista debe pertenecer a uno de tus flujos. Separa a la persona sin sesión, al proveedor y a los empleados.
2. El portal tiene dos almacenes. Encuentra los dos y di en qué función se lee cada uno.
3. Un flujo empieza en el portal y va hacia un externo. ¿Cuál es, y quién elige adónde va?

Puedes dibujar en papel y usar una tabla de flujos en el archivo. Compara con la [respuesta](../answers/README.es.md#dibujar-el-flujo-de-datos).

## Resumen

Cuatro tipos de cosas bastan: externos, procesos, almacenes y flujos numerados. Saca las entradas del programa y no de las pantallas, y busca en el código lo que sale. Una página, con nombres que todos entiendan.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Quién atacaría](../who-would-attack/README.es.md) · [Siguiente: Fronteras de confianza](../trust-boundaries/README.es.md)

# Política de contenido (CSP)

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Escribir una política que detiene un script aunque falle el escape

## Prerrequisitos

[Scripts en un comentario](../scripts-in-a-comment/README.es.md), con los comentarios ya escapados, y la carpeta `other-site`.

## Conceptos

El escape funciona en cada línea de cada plantilla, hasta que alguien escribe `safe` con prisa. Una segunda defensa no debería depender de esa línea. El portal sabe algo que el navegador no sabe: sus páginas no tienen ningún script. Si el portal lo dice en un encabezado, el navegador puede rechazar cualquier script que aparezca.

Ese encabezado es `Content-Security-Policy`. Cada parte, llamada directiva, responde a una pregunta:

| Directiva | Lo que dice |
|---|---|
| `default-src 'none'` | No cargues ni ejecutes nada: ningún script, estilo, imagen, fuente o conexión. Es la respuesta para cada tipo que no tiene una directiva propia |
| `form-action 'self'` | Los formularios van solo al portal. `default-src` no cubre esto |
| `base-uri 'none'` | Ninguna etiqueta cambia el comienzo de las direcciones relativas. `default-src` tampoco cubre esto |

Empieza con "nada" y abre lo que las páginas necesitan. Una página que necesita un script propio tiene dos opciones honestas: un archivo, permitido por `script-src 'self'`, o un **nonce**. Un nonce es un valor aleatorio, nuevo en cada respuesta, escrito en la política y en el script bueno. Un script que insertó un visitante no lo conoce. `'unsafe-inline'` permite todo script dentro de la página, y así renuncia a la defensa.

El costo es trabajo. Cada imagen o script nuevo de otro lugar pide un cambio en la política, y un sistema antiguo se rompe el primer día. [MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP) tiene la lista completa, y la actividad muestra cómo empezar sin romper nada.

## Ejemplos

Primero la demostración, en `tests/test_security.py`:

```python
def test_every_answer_has_the_policy(visitor, log_in):
    for answer in (visitor.get("/login"), visitor.get("/orders"), log_in("ana").get("/orders/1")):
        assert "default-src 'none'" in answer.headers.get("content-security-policy", "")
```

Crea `app/headers.py`:

```python
"""What the browser may do with an answer of the portal."""

HEADERS = {
    # The pages have no script, style, image or connection. A script that enters by mistake does not run.
    "Content-Security-Policy": "default-src 'none'; form-action 'self'; base-uri 'none'",
}
```

En `app/main.py`, impórtalo y añade este middleware en `create_app`, después de la función `only_this_machine`:

```python
from app.headers import HEADERS


    # The last one added is the first one to run, so it also sees the refusals and the errors above.
    @app.middleware("http")
    async def every_answer_has_headers(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        response = await call_next(request)
        response.headers.update(HEADERS)
        return response
```

Las pruebas pasan, pero solo demuestran que el encabezado existe. Para demostrar que protege, rompe la primera defensa **por un momento**: vuelve a poner `|safe` después de `comment.text`, inicia el portal, abre el pedido 1 como Ana y mira el comentario de la última lección. Si borraste `data`, envíalo otra vez. Pulsa F12 y lee la consola.

## Resultados esperados

El título no cambia. Chromium 159, en Linux, dice el motivo. Acortamos el mensaje:

```text
Executing inline event handler violates the following Content Security Policy directive 'default-src 'none''.
[...] The action has been blocked.
```

El fallo de la última lección está abierto en este momento, y no se ejecuta. Ahora quita `|safe` otra vez y ejecuta las pruebas. Mantén las dos defensas: la política es la red debajo del escape, y no un reemplazo.

También puedes notar que `fetch("/orders")`, escrito en la consola del portal como en M03, ahora falla con un mensaje sobre `connect-src`. La página no puede conectarse a nada, ni siquiera al propio portal.

## Errores comunes

Añadir `'unsafe-inline'` porque un script dejó de funcionar: los scripts insertados también vuelven. Un nonce fijo, escrito en la plantilla: el atacante lo copia de la página. Permitir un host entero de archivos públicos: cualquiera puede tener ahí un archivo que ayude. Escribir `none` sin las comillas simples: se convierte en el nombre de un host. Olvidar quitar `|safe` después del experimento: la prueba de la última lección lo detecta.

## Seguridad

Abre la primera defensa solo en tu copia, y solo durante el experimento. En un equipo, una política demasiado estricta impide trabajar a la gente, y la gente la desactiva. Empieza observando, como en la actividad.

## Actividad guiada

1. Con `|safe` en la plantilla, imagina cada uno de estos comentarios, uno a la vez. ¿La política lo detiene? (a) `<b>bold</b>`; (b) una imagen de `http://127.0.0.1:9000`; (c) un formulario falso, "escribe tu contraseña otra vez", que envía a `http://127.0.0.1:9000`; (d) un enlace con el texto "Continue" a esa misma dirección. Prueba dos de ellos y después quita `|safe`.
2. Copia la página pequeña a una carpeta tuya, iníciala y abre `http://127.0.0.1:9100`. Se ejecutan dos scripts, y solo uno es tuyo. Cambia la función `answer` en `page.py`, para que solo se ejecute el script de la página:

```bash
cp -r ../application-security-study-guide/practice/m05/content-security-policy ../policy
cd ../policy
python page.py
```

3. Detenla e iníciala con `python page.py report`. El nombre del encabezado pasa a ser `Content-Security-Policy-Report-Only`. ¿Qué hace la página ahora, y qué aparece en la terminal? Úsalo para escribir un plan, en cuatro pasos, para una tienda con 200 páginas antiguas.

Compara con la [respuesta](../answers/README.es.md#política-de-contenido-csp).

## Resumen

La política le dice al navegador qué usan realmente las páginas, y todo lo demás se rechaza. Empieza con `'none'`, abre poco, usa un nonce para un script dentro de la página y observa antes de bloquear. Detiene el script cuando falla el escape. No detiene un texto falso ni un enlace.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Scripts en un comentario](../scripts-in-a-comment/README.es.md) · [Siguiente: Formularios de otro sitio](../forms-from-another-site/README.es.md)

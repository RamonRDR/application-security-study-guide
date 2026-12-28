# Páginas dentro de páginas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Evitar que otro sitio muestre el portal dentro de su propia página

## Prerrequisitos

[CORS sin agujeros](../cors-without-holes/README.es.md), el archivo `app/headers.py` y la carpeta `other-site`.

## Conceptos

Una página puede mostrar otra dentro de ella, en un `iframe`. La página de fuera no puede leer la de dentro, porque los orígenes son distintos. Pero elige el tamaño, la posición y la transparencia del marco. Puede hacer invisible el portal y poner su propio dibujo en el mismo lugar. Carla cree que pulsa "Mostrar los precios", y el clic cae en "Approve 3500 cents". Esto es clickjacking.

Mira qué hacen aquí las últimas defensas. El formulario es verdadero, está en una página verdadera del portal y tiene el token correcto. `Origin` es el portal. Todo es verdad, menos lo que ve Carla. **La página tiene que negarse a estar dentro de otra.** Dos encabezados lo dicen:

| | `frame-ancestors` en la política | `X-Frame-Options` |
|---|---|---|
| Nadie | `'none'` | `DENY` |
| Solo el mismo origen | `'self'` | `SAMEORIGIN` |
| Un socio | Su origen, como `https://intranet.nortefrio.example` | Imposible. [`ALLOW-FROM` es obsoleto](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Frame-Options), y los navegadores lo ignoran |

Cuando existen los dos, el [estándar de HTML](https://html.spec.whatwg.org/multipage/speculative-loading.html#the-x-frame-options-header) le dice al navegador que ignore el antiguo. Mantenlo solo para navegadores antiguos, y con el mismo sentido. Un detalle: [`default-src 'none'` no cubre los marcos](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/frame-ancestors) alrededor de la página. Tu política estricta todavía los permite.

## Ejemplos

Crea `frame.html` en `other-site`. Aquí el marco es visible. Solo necesitamos demostrar que el portal lo acepta:

```html
<!doctype html>
<h1>Cheap boxes</h1>
<p>Press the button to see our prices.</p>
<iframe src="http://127.0.0.1:8000/orders/2" width="700" height="500"></iframe>
```

Inicia el portal y el otro sitio. Inicia sesión como `carla`, abre `http://127.0.0.1:9000/frame.html` y pulsa "Approve 3500 cents" dentro del marco. Después escribe la prueba, en `tests/test_security.py`:

```python
def test_no_other_page_shows_the_portal(log_in):
    headers = log_in("ana").get("/orders/2").headers
    assert "frame-ancestors 'none'" in headers.get("content-security-policy", "")
    assert headers.get("x-frame-options") == "DENY"
```

Cambia `HEADERS`, en `app/headers.py`, y borra la marca `page-inside-another-page` de `app/main.py`:

```python
HEADERS = {
    # The pages have no script, style, image or connection. A script that enters by mistake does not run.
    "Content-Security-Policy": "default-src 'none'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'",
    # The same as frame-ancestors, for old browsers.
    "X-Frame-Options": "DENY",
}
```

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py page-inside-another-page
```

## Resultados esperados

Antes de la corrección, el clic dentro de la página del otro sitio aprueba el pedido. Se puede ver en el portal:

```text
Serra Azul: Packing tape, 3500 cents, approved
```

Después de ella, el marco no tiene el portal, y la consola de Chromium 159, en Linux, lo explica:

```text
Framing 'http://127.0.0.1:8000/' violates the following Content Security Policy directive:
"frame-ancestors 'none'". The request has been blocked.
```

Las pruebas pasan, y el verificador no encuentra problemas. Desde `localhost:9000`, el marco solo mostraba `Log in first` incluso antes de la corrección, porque `SameSite=Lax` no envía la cookie a un marco de otro sitio.

## Errores comunes

Escribir `frame-ancestors` en una etiqueta `meta` de la página: los navegadores la ignoran ahí. Proteger solo la página de la lista: el botón está en la página del pedido. Confundirla con `frame-src`, que dice qué pueden mostrar nuestras páginas dentro de ellas. Un script que comprueba si la página está sola: la página de fuera puede desactivar los scripts del marco, y nuestra política no tiene scripts de todos modos.

## Seguridad

El marco visible es la demostración completa. No hace falta ocultarlo ni alinear un botón falso. En un informe sobre un sistema que tienes permiso para probar, "esta página acepta estar dentro de otra, y tiene este botón" basta. Borra la carpeta `data` para volver a abrir el pedido 2.

## Actividad guiada

1. Para cada respuesta de un servidor, di si un navegador moderno deja que `https://other-site.example` muestre la página: (a) `Content-Security-Policy: default-src 'none'`; (b) `X-Frame-Options: ALLOW-FROM https://intranet.nortefrio.example`; (c) `X-Frame-Options: DENY` junto con `Content-Security-Policy: frame-ancestors https://other-site.example`; (d) `Content-Security-Policy: frame-ancestors 'self'`.
2. La intranet de Nortefrio, en `https://intranet.nortefrio.example`, quiere mostrar los pedidos que esperan aprobación dentro de su primera página. El portal está en `https://stockgate.nortefrio.example`. Diséñalo: qué página puede estar en un marco, qué encabezado envía, qué puede contener y qué debe quedar fuera de ella.
3. Explica a un colega, en dos frases, por qué el token de los formularios no evita el clickjacking.

Compara con la [respuesta](../answers/README.es.md#páginas-dentro-de-páginas).

## Resumen

Un marco deja que otra página elija qué ve la persona alrededor de tus botones. Rechaza los marcos en toda respuesta con `frame-ancestors 'none'`, y repítelo con `X-Frame-Options` para navegadores antiguos. Si una página de verdad tiene que estar dentro de otra, abre solo esa página, solo para ese origen, y deja fuera los botones peligrosos.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: CORS sin agujeros](../cors-without-holes/README.es.md) · [Siguiente: Encabezados con motivo](../headers-with-a-reason/README.es.md)

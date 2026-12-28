# Encabezados con motivo

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Elegir los encabezados de seguridad de un servicio y probar que toda respuesta los tiene

## Prerrequisitos

[Páginas dentro de páginas](../pages-inside-pages/README.es.md) y el archivo `app/headers.py`.

## Conceptos

Las listas de encabezados de seguridad son fáciles de encontrar y de pegar, y hay sitios que les ponen una nota. Un encabezado pegado que nadie entiende causa dos problemas: rompe algo más tarde, y alguien los quita todos. Da a cada encabezado un motivo y conoce su costo:

| Encabezado | Motivo en Stockgate | Costo |
|---|---|---|
| `Content-Security-Policy` | Un script insertado no se ejecuta, y ninguna otra página muestra el portal | Cada tipo nuevo de contenido pide un cambio |
| `X-Frame-Options: DENY` | El mismo rechazo de marcos, para navegadores antiguos | Una línea más que mantener igual a la política |
| `X-Content-Type-Options: nosniff` | El navegador no adivina que un texto es en realidad un script o una página | Un script o estilo con el tipo equivocado deja de funcionar |
| `Referrer-Policy: same-origin` | Un sitio abierto desde un pedido no conoce la dirección de ese pedido | Los socios no ven que una visita vino del portal |
| `Cross-Origin-Resource-Policy: same-origin` | Otro origen no carga un documento del portal como imagen o script | Nadie puede usar nuestras imágenes en otro sitio |
| `Cross-Origin-Opener-Policy: same-origin` | Una página que abrió el portal en una ventana nueva no conserva control sobre esa ventana | Un inicio de sesión o un pago en una ventana de otro sitio puede dejar de funcionar |
| `Cache-Control: no-store` | En un equipo compartido, el botón "atrás" no muestra un pedido después de cerrar la sesión | El navegador pide todo otra vez |

Un encabezado es distinto: `Strict-Transport-Security`, o HSTS. Dice "durante este número de segundos, usa solo HTTPS conmigo". Cierra las visitas sin cifrado. Pero el navegador lo **recuerda**. Si tu certificado falla mañana, la persona no tiene un botón para continuar, y no puedes retirar la orden [sin un HTTPS que funcione](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Strict-Transport-Security). Envíalo solo cuando HTTPS esté listo para quedarse, y empieza con un tiempo corto.

## Ejemplos

Un encabezado solo protege las respuestas que lo tienen, y la gente prueba solo la página que salió bien. Esta prueba pide seis tipos de respuesta. Ponla en `tests/test_security.py` y añade a los imports del principio lo que falte: `policy`, de `app`, y `HEADERS`, de `app.headers`.

```python
def test_every_kind_of_answer_has_every_header(portal, visitor, log_in, monkeypatch):
    @portal.get("/broken")
    def broken():
        raise RuntimeError("practice")

    monkeypatch.setitem(policy.RULES, "GET /broken", policy.ANYONE)
    stranger = TestClient(portal, base_url="http://127.0.0.1", client=("192.0.2.10", 50000))
    ana = log_in("ana")
    answers = [ana.get("/orders"), ana.get("/", follow_redirects=False), visitor.get("/orders"),
               stranger.get("/orders"), visitor.get("/nothing"), visitor.get("/broken")]
    assert [answer.status_code for answer in answers] == [200, 303, 401, 403, 404, 500]
    assert "Cache-Control" in HEADERS
    for answer in answers:
        assert {name: answer.headers.get(name) for name in HEADERS} == HEADERS


def test_https_is_remembered_only_when_it_exists(visitor, monkeypatch):
    assert "strict-transport-security" not in visitor.get("/login").headers
    monkeypatch.setenv("STOCKGATE_HTTPS", "1")
    assert visitor.get("/login").headers.get("strict-transport-security") == "max-age=31536000"
```

Completa `app/headers.py`:

```python
"""What the browser may do with an answer of the portal. Each header has a reason, and every answer has them all."""
import os

HEADERS = {
    # The pages have no script, style, image or connection. A script that enters by mistake does not run.
    "Content-Security-Policy": "default-src 'none'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'",
    # The same as frame-ancestors, for old browsers.
    "X-Frame-Options": "DENY",
    # A document is what its type says, even if its content looks like a page.
    "X-Content-Type-Options": "nosniff",
    # Another site does not learn which order was open.
    "Referrer-Policy": "same-origin",
    # Another site does not load a document as an image, or keep a hold on this window.
    "Cross-Origin-Resource-Policy": "same-origin",
    "Cross-Origin-Opener-Policy": "same-origin",
    # After the logout, the button "back" does not show an order.
    "Cache-Control": "no-store",
}


def headers() -> dict[str, str]:
    if os.environ.get("STOCKGATE_HTTPS") == "1":
        return {**HEADERS, "Strict-Transport-Security": "max-age=31536000"}
    return HEADERS
```

En `app/main.py`, cambia el import a `from app.headers import headers`, y en el middleware usa `response.headers.update(headers())`. Después comprueba el módulo entero:

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py M05
```

## Resultados esperados

Antes del cambio, las dos pruebas fallan. Después de él, todas pasan, y el verificador muestra:

```text
3 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

Prueba un motivo a mano: abre un pedido, cierra la sesión y pulsa el botón "atrás". En Chromium 159, en Linux, el pedido aparecía otra vez sin `no-store`. Con él, el navegador preguntó al portal, y la página mostró `Log in first`.

Tres encabezados conocidos quedaron fuera a propósito. `X-XSS-Protection` está obsoleto y [podía crear fallos](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-XSS-Protection) en navegadores antiguos. `Permissions-Policy` limita la cámara, la ubicación y otros, y estas páginas no ejecutan ningún script que pudiera pedirlos. `Cross-Origin-Embedder-Policy` sirve a páginas que necesitan funciones especiales del navegador.

## Errores comunes

Elegir `Referrer-Policy: no-referrer` "porque es más estricto": el navegador entonces envía `Origin: null` en nuestros propios formularios, y el portal rechaza su propio inicio de sesión con 403. Lo probamos. Poner los encabezados en cada función: la siguiente función se olvida. Ponerlos solo en el proxy: las pruebas de la aplicación no los ven, y otro camino al servicio no tiene ninguno. Enviar HSTS por `http`: el navegador lo ignora.

## Seguridad

No actives `STOCKGATE_HTTPS` para "probar" HSTS con un dominio real, y nunca añadas `includeSubDomains` en una empresa sin tener la lista de sus subdominios. Un sitio que pone notas a los encabezados envía peticiones a la dirección que escribes: úsalo solo con sistemas tuyos.

## Actividad guiada

1. En `app/main.py`, mueve la función `every_answer_has_headers`, con su decorador, encima de `only_this_machine`. ¿Cuáles de las seis respuestas pierden los encabezados? Predícelo, ejecuta la prueba y devuelve la función a su lugar.
2. Otro servicio de Nortefrio entrega las fotos públicas de los productos, que los proveedores muestran en sus propios sitios. Alguien copió en él los siete encabezados de Stockgate. ¿Cuáles rompen o perjudican este servicio, y qué enviarías tú?
3. El sitio `https://nortefrio.example` quiere HSTS por un año con `includeSubDomains`. Una página antigua de la impresora solo responde en `http://printer.nortefrio.example`. ¿Qué les pasa a los empleados, y qué plan propones?
4. Compara tu portal con la etapa terminada: copia su prueba y mira las diferencias.

```bash
cp ../application-security-study-guide/stockgate/0.5/tests/test_browser.py tests/
python -m pytest -q
git diff --no-index --stat app ../application-security-study-guide/stockgate/0.5/app
```

Compara con la [respuesta](../answers/README.es.md#encabezados-con-motivo).

## Resumen

Elige cada encabezado por un motivo, escribe el motivo al lado y prueba todo tipo de respuesta, también los rechazos y los errores. Trata HSTS como una promesa que no puedes deshacer rápido. Un encabezado nunca repara el código: limita el daño cuando el código falla.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Páginas dentro de páginas](../pages-inside-pages/README.es.md)

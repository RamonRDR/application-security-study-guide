# M05: Respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## En qué confía el navegador

1. La ruta nunca cuenta:

| Dirección | Mismo origen | Mismo sitio | Por qué |
|---|---|---|---|
| (a) | Sí | Sí | Solo la ruta es distinta |
| (b) | No | No | El esquema es distinto, y cuenta para los dos |
| (c) | No | Sí | Otro puerto |
| (d) | No | Sí | Otro subdominio del mismo dominio registrado |
| (e) | No | No | El dominio registrado es `other-site.example`. Un nombre se lee desde el final |

2. Desde `127.0.0.1:9000` nada cambia: el botón causa un 200 y el enlace abre los pedidos, porque es el mismo sitio. Desde `localhost:9000` el botón sigue causando un 401, y ahora el enlace también muestra `Log in first`. `Strict` no envía la cookie ni cuando la persona sigue un enlace. No dice nada sobre otro puerto. Lo comprobamos en Chromium 159.

3. Una buena respuesta nombra acciones, y no lectura. Por ejemplo: un formulario oculto que cambia el teléfono de Ana, enviado desde una dirección del mismo sitio; la página de un pedido mostrada dentro de la otra página, para que Carla pulse "Approve" sin saberlo. Otras lecciones de este módulo demuestran esas dos. "Lee los precios" es incorrecto aquí: el navegador lo impide.

[Volver a la lección](../what-the-browser-trusts/README.es.md)

## Scripts en un comentario

1. La primera ejecución muestra ocho problemas. La tercera línea no necesita comillas ni etiqueta, y la quinta no tiene ningún carácter que un escape cambie:

```text
item   <b>Boxes</b>             the text created an element or an attribute
item   Nuts & bolts < 5 mm      ok
note   x onfocus=practice()     the text created an element or an attribute
note   x" onfocus="practice()   the text created an element or an attribute
site   JavaScript:practice()    the text is an address that runs
site   #" onclick="practice()   the text created an element or an attribute
color  "; practice(); "         the text became code of the script
color  </script><b>blue</b>     the text created an element or an attribute
color  dark "sea" blue          the text became code of the script
```

Una solución, que también está en `fixed.py`. `python try_label.py fixed` la ejecuta, y las nueve líneas terminan en `ok`:

```python
def web_address(text: str) -> str:
    """Escaping does not change what an address does, so only two schemes are accepted."""
    return text if urlsplit(text).scheme in ("http", "https") else "#"


def script_value(text: str) -> str:
    """A JSON text, without the sign that could close the script."""
    return json.dumps(text).replace("<", "\\u003c")


def label(item: str, note: str, site: str, color: str) -> str:
    return f"""<!doctype html>
<h1>{escape(item)}</h1>
<input name="note" value="{escape(note)}">
<a href="{escape(web_address(site))}">Site of the supplier</a>
<script>const color = {script_value(color)};</script>
"""
```

La última línea del ejercicio no es un ataque. Es un color honesto con comillas, y también rompe la primera versión: un escape correcto también arregla errores comunes. En una página real, no escribas HTML con `f"..."`. Una plantilla con escape automático se ocupa de los dos primeros lugares. En Jinja2, el filtro `tojson` se ocupa del cuarto. La dirección sigue siendo una decisión tuya.

2. Dos buenas formas. Aceptar una notación pequeña, como `*bold*`: primero escapa el texto entero, y solo después cambia los asteriscos por una etiqueta que escribe el portal. O aceptar HTML y pasarlo por una biblioteca mantenida, que lo reconstruye a partir de una lista corta de etiquetas y atributos, siempre actualizada. Un filtro tuyo con expresiones regulares no es una tercera forma: el navegador acepta HTML roto que tu expresión no espera.

3. Una solución, con `import re`, `from pathlib import Path` y `from app import pages` al principio. También busca `autoescape`, que puede desactivar la protección de un bloque entero:

```python
def test_no_template_turns_the_escape_off():
    folder = Path(pages.__file__).parent / "templates"
    assert not [path.name for path in folder.glob("*.html")
                if re.search(r"\|\s*safe|autoescape", path.read_text(encoding="utf-8"))]
```

[Volver a la lección](../scripts-in-a-comment/README.es.md)

## Política de contenido (CSP)

1. Probamos los cuatro en Chromium 159:

- (a) Pasa. La política limita lo que se carga y se ejecuta, y no el HTML en sí.
- (b) Se detiene, por `default-src 'none'`. Una imagen también es una forma de enviar datos fuera, dentro de su dirección.
- (c) El formulario aparece, y su envío se bloquea por `form-action 'self'`.
- (d) Pasa. Quien lo sigue sale del portal. Ninguna directiva reemplaza el escape.

2. Una solución, que también está en `fixed.py`. Crea el nonce dentro de la función, con `import secrets` al principio, para que cada respuesta tenga otro:

```python
def answer() -> tuple[str, str]:
    nonce = secrets.token_urlsafe(16)
    policy = f"default-src 'none'; script-src 'nonce-{nonce}'; base-uri 'none'; report-uri /reports"
    page = f"""<!doctype html>
<title>Total</title>
<p>Script of the page: <b id="own">did not run</b></p>
<p>Inserted script: <b id="inserted">did not run</b></p>
<script nonce="{nonce}">document.getElementById("own").textContent = "ran"</script>
{INSERTED}
"""
    return policy, page
```

La página ahora muestra `ran` en la primera línea y `did not run` en la segunda. Si también escribiste el nonce en el script insertado, confiaste en un texto por el lugar donde estaba.

3. Los dos scripts se ejecutan otra vez, y el navegador envía un informe sobre el insertado. Lo acortamos:

```text
report: '{"csp-report":{"document-uri":"http://127.0.0.1:9100/", [...] "disposition":"report","blocked-uri":"inline","line-number":6, [...]}}'
```

Un ejemplo de plan:

1. Envía la política estricta en modo de solo informe en todas las páginas, y reúne los informes durante unas semanas.
2. Agrúpalos. Mueve los scripts de la tienda a archivos o dales un nonce, y haz la lista de los hosts que de verdad se necesitan.
3. Bloquea primero en las páginas que más importan y menos cambian, como la de pago.
4. Bloquea en todas y mantén los informes activados, porque un informe nuevo puede ser un error de un colega o un ataque.

Un buen plan observa antes de bloquear, quita `'unsafe-inline'` en vez de aceptarlo para siempre y trata los informes como textos de visitantes. La página usa `report-uri`, que es antiguo y simple. El estándar ahora prefiere [`report-to`](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/report-to), y un servicio real puede enviar los dos.

[Volver a la lección](../content-security-policy/README.es.md)

## Formularios de otro sitio

1. El ataque funciona en los tres:

- (a) `http://127.0.0.1:9000` empieza con ese texto, y `http://127.0.0.1.other-site.example` también. Compara el valor entero.
- (b) El valor es el mismo para todos. Bruno lo lee en su propia página y lo escribe en el formulario falso.
- (c) `Strict` también compara sitios, y el puerto 9000 del mismo host es el mismo sitio. Ayudaría contra `localhost:9000`, donde `Lax` ya bastaba para un formulario.

2. Nada. `check_form` deja pasar todo GET, y `Lax` envía la cookie con un enlace. Cualquier página con un enlace a esa dirección, con cualquier texto, hace que Carla apruebe. Los programas que abren enlaces para buscar virus o mostrar una vista previa también pueden hacerlo, si tienen una sesión. Un buen flujo: el correo tiene un enlace a `GET /orders/2`, que solo muestra el pedido, y Carla pulsa ahí el botón "Approve 3500 cents". Es un POST con el token, y Carla ve el precio antes de decidir.

3. Una solución, con `from app.forms import token_of` al principio. Un token en `data` reemplaza el que añade `Browser`:

```python
def test_the_token_of_bruno_does_not_work_for_ana(log_in):
    ana, bruno = log_in("ana"), log_in("bruno")
    form = {"phone": "555-0666", "greeting": "Hello", "form_token": token_of(bruno.cookies["stockgate_session"])}
    assert ana.post("/profile", data=form).status_code == 403
    assert "555-0666" not in ana.get("/profile").text
```

La respuesta es 403. La línea con `hmac.compare_digest` lo decide: calcula el token de la sesión que llegó en la cookie, que es la de Ana. La prueba no envía `Origin`, así que aquí el token trabaja solo.

[Volver a la lección](../forms-from-another-site/README.es.md)

## CORS sin agujeros

1. Las cuatro aceptan a alguien más:

```text
origin of the page                                  A  B  C  D  E
https://app.nortefrio.example                       R  R  R  R  -
https://other-site.example                          R  -  -  -  -
null                                                R  R  -  -  -
https://evilnortefrio.example                       R  -  R  -  -
https://app.nortefrio.example.other-site.example    R  -  -  R  -
http://app.nortefrio.example                        R  -  R  -  -
```

La última línea es fácil de olvidar. Sin HTTPS, alguien en la misma red puede escribir las respuestas de `http://app.nortefrio.example`, y la regla C deja que esa página lea los datos privados.

2. Una solución, que también está en `fixed.py`. `python try_origins.py fixed` la ejecuta:

```python
ALLOWED = {PARTNER}


def rule_e(origin):
    headers = {"Vary": "Origin"}
    if origin in ALLOWED:
        headers.update(allow(origin))
    return headers
```

Un segundo socio es una línea más en `ALLOWED`. Cuando la lista crece, eso es bueno: alguien tiene que escribir cada nombre.

3. La primera: todos los orígenes. El navegador rechaza `*` con cookies, así que el middleware, en la versión de esta guía, ayuda demasiado: responde con el origen que preguntó. Enviamos `https://other-site.example` y lo recibimos de vuelta, con el permiso de credenciales. La segunda: cualquier nombre que termina con esas letras, como `https://evilnortefrio.example`, porque `.*` acepta todo, y el punto antes de `example` acepta cualquier carácter. Una mejor:

```python
app.add_middleware(CORSMiddleware, allow_origins=["https://app.nortefrio.example"], allow_credentials=True)
```

Una buena respuesta también pregunta antes si la cookie es realmente necesaria. Si los datos son públicos, `*` sin credenciales es más simple y seguro.

[Volver a la lección](../cors-without-holes/README.es.md)

## Páginas dentro de páginas

1. (a) Sí. `default-src` no dice nada sobre quién muestra la página. (b) Sí. El valor es obsoleto, el navegador ignora el encabezado, y no queda nada. (c) Sí. La política nombra ese sitio, y el encabezado antiguo se ignora. Probamos la misma pareja en dos puertos locales en Chromium 159, y la página apareció. (d) No. Solo las páginas del mismo origen pueden mostrarla.

2. Un ejemplo de diseño:

- Una página nueva, `/waiting`, solo para los empleados, con un número y una lista de artículos. Las otras páginas siguen con `'none'`.
- Envía `frame-ancestors https://intranet.nortefrio.example` y ningún `X-Frame-Options`, porque el encabezado antiguo no puede nombrar a un socio.
- No tiene ningún formulario. Cada artículo es un enlace que abre el portal en una pestaña nueva, con `target="_blank"`, y la aprobación ocurre allí, con la dirección del portal visible.
- Los dos nombres son el mismo sitio, así que `SameSite=Lax` se queda como está. Con un socio de otro dominio, la cookie necesitaría `SameSite=None`, y eso debilita todas las páginas.

Una buena respuesta abre una página y no el portal, nombra un origen exacto, no tiene ningún botón que cambie datos y dice qué pasa con la cookie.

3. Por ejemplo: "El token prueba que el formulario vino de nuestra página, y en este ataque así fue. La persona fue engañada sobre lo que estaba pulsando, y solo el navegador puede evitarlo, no mostrando nuestra página ahí."

[Volver a la lección](../pages-inside-pages/README.es.md)

## Encabezados con motivo

1. El 403 del extraño y el 500. Los dos se crean dentro de `only_this_machine`, que ahora es la más externa, así que salen sin pasar por tu función. El 401, el 404 y la redirección vienen de dentro y conservan los encabezados. El último middleware añadido es el primero en recibir la petición y el último en tocar la respuesta.

2. Un ejemplo de revisión:

- `Cross-Origin-Resource-Policy: same-origin` lo rompe: las fotos desaparecen de los sitios de los proveedores. Envía `cross-origin`.
- `Cache-Control: no-store` lo perjudica: cada visita descarga todas las fotos otra vez. Los archivos públicos piden un caché largo, como `public, max-age=86400`.
- `nosniff` es el importante aquí, junto con el `Content-Type` correcto en cada foto.
- La política, los marcos, el referrer y la ventana no hacen daño, y hacen poco por una foto. Mantener la política estricta cuesta poco, por si un archivo se abre como página.

Una buena respuesta encuentra los dos primeros, da un valor para cada uno y no dice "quita todo".

3. Quien visita el sitio principal ya no puede abrir la página de la impresora: el navegador cambia `http` por `https`, y nadie responde ahí. Quitar el encabezado no ayuda, porque cada navegador lo recuerda hasta un año. Un plan:

1. Haz la lista de los subdominios, y da HTTPS a la impresora o un nombre fuera de ese dominio.
2. Envía `max-age=300`, sin los subdominios, y observa.
3. Súbelo a una semana, añade `includeSubDomains` y después súbelo a un año.
4. Si algo sale mal, envía `max-age=0` por HTTPS. Solo funciona para los navegadores que vuelvan a visitar.

4. Las pruebas de la etapa pasan en tu portal. Las diferencias que quedan deben ser pequeñas: el número de la versión, comentarios y lo que hiciste a tu manera en los módulos anteriores. Mira cada una y decide si la tuya es una elección o algo que olvidaste. Las marcas que siguen en el código esperan a los módulos M06, M07 y M08.

[Volver a la lección](../headers-with-a-reason/README.es.md)

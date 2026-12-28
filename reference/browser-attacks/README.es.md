# Ataques por el navegador

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Lo que otra página o un script insertado puede hacer con el navegador de una persona, y la defensa para cada caso.

## Same-Origin Policy

La regla del navegador que impide que una página lea las respuestas de otro origen. El origen es el esquema, el host y el puerto.

**Forma**

```text
origin = scheme + host + port
```

**Ejemplo**

```text
http://127.0.0.1:8000    the portal
http://127.0.0.1:9000    another origin, same site
http://localhost:8000    another origin, another site
```

**Cuidado:** Impide la lectura, y en general no el envío. Un formulario de otro sitio todavía llega a tu servidor.

**Aprende:** [En qué confía el navegador](../../modules/m05/what-the-browser-trusts/README.es.md) · [Documentación](https://developer.mozilla.org/en-US/docs/Web/Security/Same-origin_policy)

## Stored XSS

Un texto guardado por un visitante se ejecuta como script en el navegador de quien abre la página, con la sesión de esa persona.

**Forma**

```text
a visitor saves a text, the page writes it as HTML, the browser of another person runs it
```

**Ejemplo**

```python
@pytest.mark.parametrize("text", ["<script>practice()</script>", '<img src="x" onerror="practice()">', "<b>bold</b>"])
def test_a_comment_is_text(log_in: LogIn, text: str) -> None:
    ana = log_in("ana")
    page = ana.post("/orders/1/comments", data={"text": text}).text
    assert text not in page and "&lt;" in page
```

**Cuidado:** Quitar la palabra `script` del texto no lo corrige, porque una imagen también puede ejecutar código. Escapa el texto cuando se escribe la página.

**Aprende:** [Scripts en un comentario](../../modules/m05/scripts-in-a-comment/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)

## Jinja2 Autoescape

Escribe cada valor de una plantilla en una forma que el navegador muestra y no obedece. FastAPI lo activa para archivos con el final `.html`.

**Forma**

```html
<p>{{ value }}</p>
<input value="{{ value }}">
```

**Ejemplo**

```html
<ul>{% for comment in comments %}<li>{{ comment.author }}: {{ comment.text }}</li>{% endfor %}</ul>
```

**Cuidado:** El filtro `safe` lo desactiva para ese valor. Escribe siempre comillas alrededor de un atributo, y para una dirección en `href` acepta solo `http` y `https`.

**Aprende:** [Scripts en un comentario](../../modules/m05/scripts-in-a-comment/README.es.md) · [Documentación](https://jinja.palletsprojects.com/en/stable/templates/)

## CSRF

Otro sitio envía un formulario al tuyo, y el navegador incluye la cookie de la persona. El servidor ve una sesión válida y una petición que nadie quiso.

**Forma**

```text
a cookie proves who sent it, and not that the person wanted to
```

**Ejemplo**

```python
def test_a_form_without_the_token_changes_nothing(portal: FastAPI, log_in: LogIn) -> None:
    ana, bruno = log_in("ana"), log_in("bruno")
    another = token_of(bruno.cookies["stockgate_session"])
    for token in ("", "x", another, "ñ"):
        assert ana.post("/profile", data={**NEW, "form_token": token}).status_code == 403
    assert "555-0666" not in ana.get("/profile").text
```

**Cuidado:** Un cambio hecho con GET escapa de la mayoría de las defensas, porque basta un enlace o una imagen. Un XSS en tu página las vence a todas.

**Aprende:** [Formularios de otro sitio](../../modules/m05/forms-from-another-site/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)

## CSRF Token

Un texto oculto en cada formulario que solo conocen tus propias páginas. Un formulario de otro sitio no puede tenerlo.

**Forma**

```html
<input type="hidden" name="form_token" value="{{ form_token }}">
```

**Ejemplo**

```python
def token_of(session: str) -> str:
    """A text that only the portal and its own pages know. It changes with the session, and it does not reveal it."""
    return hmac.new(session.encode(), b"form", hashlib.sha256).hexdigest()
```

**Cuidado:** Compruébalo en un solo lugar para toda la aplicación, o el próximo formulario se olvida. El token debe ser de la sesión: el de otra persona está mal.

**Aprende:** [Formularios de otro sitio](../../modules/m05/forms-from-another-site/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)

## Sec-Fetch-Site and Origin Check

Lee dos encabezados que el navegador escribe y una página no puede cambiar, y rechaza un formulario que vino de otro sitio.

**Forma**

```http
Sec-Fetch-Site: same-origin | same-site | cross-site | none
Origin: https://portal.example
```

**Ejemplo**

```python
def came_from_another_site(request: Request) -> bool:
    """Browsers write these two headers, and a page cannot change them. Other programs may not send them."""
    if request.headers.get("sec-fetch-site", "same-origin") not in ("same-origin", "none"):
        return True
    origin = request.headers.get("origin")
    return origin is not None and urlsplit(origin).netloc != request.headers.get("host")
```

**Cuidado:** Los navegadores antiguos y otros programas pueden no enviarlos, así que un encabezado ausente no prueba nada. Mantén también el token. Compara el host entero, y nunca su comienzo o su final.

**Aprende:** [Formularios de otro sitio](../../modules/m05/forms-from-another-site/README.es.md) · [Documentación](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Sec-Fetch-Site)

## CORS Origin Allowlist

Deja que un origen conocido lea respuestas privadas. Abre una parte de lo que el navegador cierra, así que un servicio que ningún otro origen necesita no tiene ninguno.

**Forma**

```http
Access-Control-Allow-Origin: https://app.example
Access-Control-Allow-Credentials: true
Vary: Origin
```

**Ejemplo**

```python
ALLOWED = {PARTNER}


def rule_e(origin):
    headers = {"Vary": "Origin"}
    if origin in ALLOWED:
        headers.update(allow(origin))
    return headers
```

**Cuidado:** Repetir cualquier origen, aceptar `null` o comparar solo el final del nombre abre los datos a extraños. CORS no detiene a los programas que no son navegadores.

**Aprende:** [CORS sin agujeros](../../modules/m05/cors-without-holes/README.es.md) · [Documentación](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS)

## Clickjacking

Otro sitio muestra tu página, invisible, dentro de la suya. La persona pulsa un botón que ve, y el clic cae en uno de los tuyos.

**Forma**

```html
<iframe src="https://portal.example/orders/2" style="opacity: 0"></iframe>
```

**Ejemplo**

```http
Content-Security-Policy: default-src 'none'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'
X-Frame-Options: DENY
```

**Cuidado:** El token del formulario no ayuda, porque el formulario es real y tiene el token correcto. Solo ayuda la negativa a estar dentro de otra página.

**Aprende:** [Páginas dentro de páginas](../../modules/m05/pages-inside-pages/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Clickjacking_Defense_Cheat_Sheet.html)

---

[Guía](../../docs/localized/README.es.md) · [Referencia](../README.es.md) · [Anterior: Patrones de control de acceso](../access-control-patterns/README.es.md) · [Siguiente: Encabezados de seguridad](../security-headers/README.es.md)

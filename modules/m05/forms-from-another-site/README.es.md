# Formularios de otro sitio

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Demostrar un CSRF y rechazar formularios que no vienen del portal

## Prerrequisitos

[Política de contenido (CSP)](../content-security-policy/README.es.md) y la carpeta `other-site`.

## Conceptos

La primera lección terminó con una advertencia: otra página puede actuar sin ver. Un formulario es la forma más simple. Cualquier página de internet puede tener un formulario que envía a Stockgate, y el navegador de Ana incluye su cookie. El portal recibe una petición correcta, de una persona con una sesión válida, que esa persona nunca quiso hacer. Esto es CSRF, cross-site request forgery.

En M03 elegiste `SameSite=Lax`, y detiene este formulario cuando viene de otro **sitio**. No detiene otro puerto ni otro subdominio, que son el mismo sitio. Tampoco hace nada cuando un simple enlace cambia datos, porque `Lax` deja pasar los enlaces. Así que el portal necesita su propia prueba de que un formulario vino de una de sus páginas:

- **Lo que dice el navegador.** En un formulario, escribe `Origin`, y los navegadores modernos también escriben `Sec-Fetch-Site`. La página no puede cambiar estos encabezados. Si indican otro origen, rechaza.
- **Lo que solo saben nuestras páginas.** Cada formulario tiene un campo oculto con un token, hecho a partir de la sesión. Otra página puede enviar un formulario, pero no puede leer el nuestro, así que no conoce el token.

La segunda todavía funciona cuando un navegador antiguo no envía ningún encabezado. La [hoja de referencia de OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html) compara las opciones.

Todo esto protege las peticiones que cambian algo. Así que una regla va primero: **GET nunca cambia datos.**

## Ejemplos

Crea `offer.html` en `other-site`. Ana ve un botón y nada sobre Stockgate:

```html
<!doctype html>
<h1>Cheap boxes</h1>
<form method="post" action="http://127.0.0.1:8000/profile">
  <input type="hidden" name="phone" value="555-0666">
  <input type="hidden" name="greeting" value="Hello">
  <button>Show the price list</button>
</form>
```

Inicia el portal y el otro sitio, inicia sesión como Ana, abre `http://127.0.0.1:9000/offer.html` y pulsa el botón. Después escribe la demostración en `tests/test_security.py`:

```python
def test_a_form_of_another_site_changes_nothing(log_in):
    ana = log_in("ana")
    form = {"phone": "555-0666", "greeting": "Hello"}
    assert ana.post("/profile", data=form, headers={"Origin": "http://127.0.0.1:9000"}).status_code == 403
    assert ana.post("/profile", data={**form, "form_token": "x"}).status_code == 403
    assert "555-0666" not in ana.get("/profile").text
```

La comprobación necesita saber la regla de cada dirección. En `app/policy.py`, añade esta función encima de `check_access`, y usa `rule = rule_of(request)` como primera línea de `check_access`:

```python
def rule_of(request: Request) -> str | set[str] | None:
    return RULES.get(f"{request.method} {request.scope['route'].path}")
```

Crea `app/forms.py`:

```python
"""Accept a form only when it left a page of the portal. The browser sends the cookie; that is not a proof."""
import hashlib
import hmac
from urllib.parse import urlsplit

from fastapi import HTTPException, Request

from app.policy import ANYONE, PARTNER, rule_of
from app.sessions import COOKIE


def token_of(session: str) -> str:
    """A text that only the portal and its own pages know. It changes with the session, and it does not reveal it."""
    return hmac.new(session.encode(), b"form", hashlib.sha256).hexdigest()


def token_for_pages(request: Request) -> dict[str, str]:
    """Every page receives `form_token` from here."""
    return {"form_token": token_of(request.cookies.get(COOKIE, ""))}


def came_from_another_site(request: Request) -> bool:
    """Browsers write these two headers, and a page cannot change them. Other programs may not send them."""
    if request.headers.get("sec-fetch-site", "same-origin") not in ("same-origin", "none"):
        return True
    origin = request.headers.get("origin")
    return origin is not None and urlsplit(origin).netloc != request.headers.get("host")


async def check_form(request: Request) -> None:
    """Run before every function, after check_access. A new form is protected without anyone remembering it."""
    rule = rule_of(request)
    if request.method in ("GET", "HEAD") or rule == PARTNER:
        return
    if came_from_another_site(request):
        raise HTTPException(403, "This form came from another site")
    if rule == ANYONE:
        # There is no session yet, so there is no token either.
        return
    sent = str((await request.form()).get("form_token", ""))
    if not hmac.compare_digest(sent.encode(), token_of(request.cookies.get(COOKIE, "")).encode()):
        raise HTTPException(403, "This form did not come from a page of your session. Open the page again")
```

El transportista que llama a `/webhooks/deliveries` no es un navegador y no tiene una cookie de la que abusar, así que queda fuera de la comprobación. En `app/main.py`, importa `check_form`, dásela a toda la aplicación, después de `check_access`, y borra la marca `form-sent-by-another-site`:

```python
from app.forms import check_form


    app = FastAPI(title="Stockgate", version=__version__, openapi_url=None,
                  dependencies=[Depends(check_access), Depends(check_form)])
```

Ahora las páginas. En `app/pages.py`, da el token a todas las plantillas:

```python
from app.forms import token_for_pages

pages = Jinja2Templates(directory=Path(__file__).parent / "templates", context_processors=[token_for_pages])
```

En `app/templates/profile.html`, escribe esta línea justo después de la etiqueta del formulario:

```html
  <input type="hidden" name="form_token" value="{{ form_token }}">
```

Los otros formularios reciben la misma línea. Copia las plantillas listas:

```bash
cp ../application-security-study-guide/stockgate/0.5/app/templates/*.html app/templates/
```

Ejecuta las pruebas ahora. Muchas antiguas fallan, porque envían formularios que ninguna página creó. Tienen que comportarse como un navegador. En `tests/conftest.py`, añade estos imports y esta clase, y usa `Browser(` en lugar de `TestClient(` dentro de `log_in`:

```python
from app.forms import token_of
from app.sessions import COOKIE


class Browser(TestClient):
    """Like a person who uses the pages: every form has the token of the session."""

    def request(self, method, url, *, data=None, **rest):
        if method == "POST":
            data = {"form_token": token_of(self.cookies.get(COOKIE) or ""), **(data or {})}
        return super().request(method, url, data=data, **rest)
```

## Resultados esperados

Antes de la corrección, la prueba falla con `assert 200 == 403`, y Ana llega a su perfil con un teléfono que no eligió. Pulsamos el botón en Chromium 159, en Linux:

| Dirección de la oferta | Antes | Después |
|---|---|---|
| `http://127.0.0.1:9000`, mismo sitio | El teléfono pasa a ser `555-0666` | 403, `This form came from another site` |
| `http://localhost:9000`, otro sitio | 401, `Log in first` | 401, `Log in first` |

La última línea es `SameSite=Lax` haciendo su parte. Todas las pruebas pasan otra vez después del cambio en `conftest.py`, y el verificador acepta `form-sent-by-another-site`, con los 13 usos normales.

## Errores comunes

Un campo oculto que nadie comprueba: es decoración. Rechazar una petición porque falta `Origin` en una dirección para otros sistemas: los programas no lo envían. Poner el token en la dirección de un enlace: queda en el historial y en los logs. Aceptar solo el token de la última carga de página: dos pestañas abiertas dejan de funcionar. "Open the page again" justo después de iniciar sesión en otra pestaña: la sesión cambió, así que la página antigua tiene un token antiguo. Esto es correcto.

## Seguridad

La oferta cambia un teléfono inventado, en tu copia, y eso basta. Un formulario así, en una página que abre una persona real, actúa en nombre de esa persona. Borra la carpeta `data` cuando termines, para recuperar el teléfono antiguo.

## Actividad guiada

1. Tres colegas proponen otras correcciones. Para cada una, di si el ataque todavía funciona y por qué: (a) aceptar el formulario cuando `Origin` empieza con `http://127.0.0.1`; (b) añadir al formulario un campo oculto con el valor `1f0c` y exigir exactamente ese valor; (c) solo cambiar la cookie a `SameSite=Strict`.
2. Nortefrio quiere un enlace en un correo, `GET /orders/2/approve`, "para que Carla apruebe con un clic". ¿Qué hacen con él las defensas de esta lección? Propón otro flujo con un clic más.
3. Bruno también tiene una cuenta, así que puede leer un token real en su propia página. Escribe una prueba que ponga el token de Bruno en un formulario enviado con la sesión de Ana. ¿Qué responde el portal, y qué línea lo decide?

Compara con la [respuesta](../answers/README.es.md#formularios-de-otro-sitio).

## Resumen

Una cookie válida prueba quién es, y no que la persona lo quiso. Rechaza un formulario cuando el navegador indica otro origen, exige un token de la sesión y comprueba ambos en un solo lugar, para toda la aplicación. Mantén `SameSite` como una capa más, y nunca cambies datos con GET.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Política de contenido (CSP)](../content-security-policy/README.es.md) · [Siguiente: CORS sin agujeros](../cors-without-holes/README.es.md)

# Proteger la cookie de sesión

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Elegir cada atributo de la cookie por el ataque que evita

## Prerrequisitos

[Identificadores de sesión](../session-identifiers/README.es.md), con `app/sessions.py` listo.

## Conceptos

Ahora nadie puede adivinar el identificador. Todavía se puede robar del lugar donde vive, el navegador, o en el camino hacia el servidor. Cuando el portal envía una cookie, puede dar instrucciones al navegador, llamadas atributos. Cada una cierra un camino y deja otros abiertos:

| Atributo | El ataque que evita | Lo que no evita |
|---|---|---|
| `HttpOnly` | Un script en la página lee la cookie y la envía fuera | El mismo script hace peticiones desde dentro de la página, y el navegador incluye la cookie |
| `Secure` | Alguien en la red lee una petición sin HTTPS | Cualquier cosa que ocurra en el navegador o en el servidor |
| `SameSite=Lax` | Otro sitio envía un formulario al portal con tu cookie | Un enlace que abre una página, y ataques desde el mismo sitio |

Otros dos atributos dicen a dónde va la cookie. `Path` elige las direcciones que la reciben, y no es una defensa: las páginas de un mismo sitio pueden alcanzarse entre sí. `Domain` hace que la cookie viaje a todos los subdominios. Sin él, solo la recibe el host que la creó, y eso es lo que queremos.

Un nombre que empieza con `__Host-` convierte estas elecciones en una regla. El navegador solo acepta una cookie así con `Secure`, con `Path=/` y sin `Domain`, así que otro subdominio no puede plantar una en su lugar. [MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie) describe cada atributo.

Los scripts en una página y los formularios de otro sitio tienen sus propias lecciones en el módulo M05. Aquí solo eliges qué hace la cookie cuando ocurren.

## Ejemplos

Inicia el portal, entra como `ana`, pulsa F12 y escribe esto en la consola. Es lo que haría un script en la página:

```text
document.cookie
```

La misma demostración como prueba, en `tests/test_security.py`:

```python
def test_the_cookie_is_closed_to_scripts(visitor):
    answer = visitor.post("/login", data={"name": "ana", "password": "ana-practice"}, follow_redirects=False)
    cookie = answer.headers["set-cookie"]
    assert "HttpOnly" in cookie and "SameSite=lax" in cookie
```

En `app/sessions.py`, reemplaza las dos últimas líneas de `start`, el comentario y `set_cookie`:

```python
    # Over HTTPS, set STOCKGATE_HTTPS=1 and the browser never sends the cookie without encryption.
    response.set_cookie(COOKIE, token, httponly=True, samesite="lax", secure=os.environ.get("STOCKGATE_HTTPS") == "1")
```

`Secure` es un ajuste porque el portal de la práctica no tiene HTTPS. En un servicio real está siempre activado.

## Resultados esperados

Antes de la corrección, la consola muestra la sesión, y la prueba falla. Después de ella, la consola muestra un texto vacío, la prueba pasa y el verificador acepta `cookie-readable-by-scripts`. Lo probamos en Chromium 159, en `http://127.0.0.1:8000`:

| Ajuste | `document.cookie` | `fetch("/orders")` en la consola |
|---|---|---|
| Antes | El identificador completo | 200 |
| `HttpOnly` | Vacío | 200 |
| `HttpOnly` y `Secure`, sin HTTPS | Vacío | 200 |

Lee la última columna. `HttpOnly` mantiene el identificador dentro del navegador, y un script todavía actúa como Ana mientras la página está abierta. La última línea es una excepción para tu propia máquina: Chromium acepta una cookie `Secure` en una dirección local sin HTTPS. En cualquier otra dirección `http`, la rechaza. Los programas y otros navegadores pueden no hacer esta excepción.

## Errores comunes

Creer que `HttpOnly` evita XSS: solo evita el robo de la cookie. Poner `Domain` "para ser explícito": abre la cookie a todos los subdominios. Confiar en el valor por defecto del navegador para `SameSite`: no todos tienen el mismo, así que escríbelo. FastAPI ya envía `Lax` por sí solo, y una elección escrita es más difícil de perder. Ver que el inicio de sesión "no funciona" después de `Secure`: el sitio probablemente está en `http`.

## Seguridad

Lee solo la cookie de tu propia sesión de práctica. Nunca pegues en la consola un texto que alguien te envió: se ejecuta con tu sesión, y esta es una forma común de robar cuentas.

## Actividad guiada

1. Para cada caso, nombra el atributo que ayuda, o di que ninguno ayuda: (a) un comentario con un script intenta enviar la cookie a otro servidor; (b) una persona usa el portal en un café y escribe la dirección sin `https`; (c) una página de otro sitio envía un formulario oculto a `/orders/2/price`; (d) alguien copia el archivo `data/stockgate.db`; (e) un script en un comentario cambia un precio mientras Ana lo lee.
2. Cambia `COOKIE` a `__Host-stockgate_session` e inicia el portal sin `STOCKGATE_HTTPS`. Predice qué pasa cuando Ana inicia sesión, y después pruébalo en el navegador. Deshaz el cambio.
3. Escribe la línea `Set-Cookie` para la sesión de un banco, en `https://bank.example`, que no necesita abrirse desde enlaces de otros sitios. Explica cada parte.

Compara con la [respuesta](../answers/README.es.md#proteger-la-cookie-de-sesión).

## Resumen

Elige cada atributo por un ataque: `HttpOnly` contra scripts que leen, `Secure` contra la red, `SameSite` contra otros sitios. Deja `Domain` fuera. Ninguno arregla una página que ejecuta el script de otra persona.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Identificadores de sesión](../session-identifiers/README.es.md) · [Siguiente: Terminar una sesión](../ending-a-session/README.es.md)

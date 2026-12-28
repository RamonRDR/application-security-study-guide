# Comentarios sin scripts: solución

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Archivos

[`app/links.py`](../../../practice/m09/comments-without-scripts/answer/app/links.py)

```python
"""Which addresses of visitors become a link."""
from urllib.parse import urlsplit


def is_web_address(link: str) -> bool:
    """Say what is accepted, and not what is refused: the browser knows more ways to write an address than a list does."""
    if not link.isprintable() or " " in link:
        return False
    try:
        parts = urlsplit(link)
    except ValueError:
        return False
    return parts.scheme in ("http", "https") and bool(parts.hostname)
```

[`app/main.py`](../../../practice/m09/comments-without-scripts/answer/app/main.py)

```diff
@@ -1,8 +1,8 @@
-"""One page with the comments about a trail. This file has defects on purpose."""
-import json
+"""One page with the comments about a trail."""
+from collections.abc import Awaitable, Callable
 from pathlib import Path
 from typing import Annotated
 
-from fastapi import FastAPI, Form, Request, Response
+from fastapi import FastAPI, Form, HTTPException, Request, Response
 from fastapi.responses import HTMLResponse, RedirectResponse
 from fastapi.staticfiles import StaticFiles
@@ -11,7 +11,11 @@
 from app import database
 from app.database import Database
+from app.links import is_web_address
 
 HERE = Path(__file__).parent
 templates = Jinja2Templates(HERE / "templates")
+templates.env.tests["web_address"] = is_web_address
+# The second defense. The page loads its own files and nothing else, so a script inside the page does not run.
+POLICY = "default-src 'none'; script-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'"
 
 
@@ -22,8 +26,15 @@
     app.mount("/static", StaticFiles(directory=HERE / "static"))
 
+    @app.middleware("http")
+    async def every_answer_has_the_policy(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
+        response = await call_next(request)
+        response.headers["Content-Security-Policy"] = POLICY
+        response.headers["X-Content-Type-Options"] = "nosniff"
+        return response
+
     @app.get("/", response_class=HTMLResponse)
     def page(request: Request, db: Database) -> Response:
         comments = [dict(row) for row in db.execute("SELECT author, text, link FROM comments ORDER BY id")]
-        return templates.TemplateResponse(request, "trail.html", {"comments": comments, "data": json.dumps(comments)})
+        return templates.TemplateResponse(request, "trail.html", {"comments": comments})
 
     @app.post("/comments")
@@ -31,4 +42,6 @@
             text: Annotated[str, Form(min_length=1, max_length=500)],
             link: Annotated[str, Form(max_length=200)] = "") -> Response:
+        if link and not is_web_address(link):
+            raise HTTPException(422, "The link must begin with http:// or https://")
         db.execute("INSERT INTO comments (author, text, link) VALUES (?, ?, ?)", (author, text, link))
         db.commit()
```

[`app/static/trail.js`](../../../practice/m09/comments-without-scripts/answer/app/static/trail.js)

```text
"use strict";
// The comments come as data, in an element that the browser does not run.
const comments = JSON.parse(document.getElementById("comments-data").textContent);

function filter() {
  const word = document.getElementById("word").value.toLowerCase();
  let shown = 0;
  document.querySelectorAll(".comment").forEach((article, number) => {
    article.hidden = !comments[number].text.toLowerCase().includes(word);
    shown += article.hidden ? 0 : 1;
  });
  // textContent writes text. innerHTML would read the word of the visitor as HTML.
  document.getElementById("total").textContent = `${shown} with ${word}`;
}

document.getElementById("filter").addEventListener("click", filter);
```

[`app/templates/trail.html`](../../../practice/m09/comments-without-scripts/answer/app/templates/trail.html)

```diff
@@ -1,3 +1,2 @@
-{# This page has defects on purpose. #}
 <!doctype html>
 <html lang="en">
@@ -8,10 +7,10 @@
 <body>
   <h1>Lake trail</h1>
-  <p><label>Show only the comments with <input id="word"></label> <button onclick="filter()">Filter</button> <span id="total"></span></p>
+  <p><label>Show only the comments with <input id="word"></label> <button id="filter">Filter</button> <span id="total"></span></p>
   {% for comment in comments %}
-  <article class="comment" data-author={{ comment.author }}>
+  <article class="comment" data-author="{{ comment.author }}">
     <h2>{{ comment.author }}</h2>
-    <p class="text">{{ comment.text|safe }}</p>
-    {% if comment.link %}<a class="link" href="{{ comment.link }}">Link of the visitor</a>{% endif %}
+    <p class="text">{{ comment.text }}</p>
+    {% if comment.link is web_address %}<a class="link" rel="nofollow ugc" href="{{ comment.link }}">Link of the visitor</a>{% endif %}
   </article>
   {% endfor %}
@@ -22,15 +21,6 @@
     <button>Send</button>
   </form>
-  <script>
-    var comments = {{ data|safe }};
-    function filter() {
-      var word = document.getElementById("word").value.toLowerCase(), shown = 0;
-      document.querySelectorAll(".comment").forEach(function (article, number) {
-        article.hidden = !comments[number].text.toLowerCase().includes(word);
-        shown += article.hidden ? 0 : 1;
-      });
-      document.getElementById("total").innerHTML = shown + " with " + word;
-    }
-  </script>
+  <script type="application/json" id="comments-data">{{ comments|tojson }}</script>
+  <script src="/static/trail.js"></script>
 </body>
 </html>
```

## Verificación

Abrimos la página en Chromium, en Linux, y enviamos un comentario para cada lugar. El título de la pestaña dice si el script se ejecutó:

```text
what was sent                                              before      after
text    <img src=x onerror="document.title='practice'">    practice    Lake trail
name    Lia onclick=document.title=1, and one click        1           Lake trail
data    </script><script>document.title="practice"...      practice    Lake trail
link    the old comment, and one click                     practice    there is no link
```

Antes de la corrección, el tercer comentario también rompió el filtro para todos: los datos terminaban a la mitad, y la consola decía `filter is not defined`. Después de ella, un filtro con `I <3` muestra `1 with i <3`.

El verificador encuentra 10 problemas en el inicio y ninguno en la solución.

## Decisiones

**Cuatro lugares, cuatro defensas.** En el texto basta el escape automático de Jinja, sin `safe`. En el atributo ya escapaba, pero no había comillas, y un espacio terminaba el valor. En los datos, `tojson` escribe `<` como `\u003c`, así que el texto no puede cerrar el `script`. En el enlace no ayuda ningún escape: `javascript:` no tiene ningún carácter especial. Allí decide el contenido de la dirección.

**El enlace se decide dos veces, con una función.** Cuando llega, el visitante recibe una explicación. Cuando se muestra, los comentarios antiguos también quedan cubiertos. Rechazado: una migración que limpia la base de datos. Es un buen segundo paso, pero la página confiaría en que se ejecutó.

**Una lista de lo que se acepta.** Los navegadores ignoran una tabulación dentro de `java script:` y los espacios antes. Una lista de comienzos malos tiene que saber todo eso. `is_web_address` pide dos esquemas y un host, y rechaza espacios y caracteres invisibles.

**Un archivo, y no un nonce.** El script es igual para todos, así que un archivo es más simple: la política nunca cambia. El script nuevo también usa `textContent`. El antiguo escribía la palabra del filtro con `innerHTML`, el quinto lugar, que ninguna búsqueda de `safe` muestra.

## Lo que quedó fuera

Cualquiera puede llenar la página de comentarios o escribir con el nombre de otra persona, porque no hay login, límite ni moderación. La política bloquea lo que se ejecuta, y no juzga lo que dice un comentario. La página no tiene estilo, y uno necesitaría `style-src 'self'` y un archivo.

## Extensiones

1. Un ejemplo de respuesta: no desde cualquier sitio. El navegador de cada lector llamaría a una dirección elegida por un extraño, que averigua quién lee y cuándo, y puede cambiar la foto después. El servicio podría recibir la foto, como en el proyecto de los documentos, y mostrarla con `img-src 'self'`. Hasta entonces, el enlace basta.
2. Lo probamos. Los scripts y el `onerror` no se ejecutan, y Chromium escribe `Executing inline script violates the following Content Security Policy directive` en la consola. El HTML todavía aparece: texto en negrita, un título falso o un enlace con cualquier texto. La política es una red, y no un motivo para conservar `safe`.
3. Mostrar el host al lado del enlace, para que el lector vea adónde va. Marcarlo con `rel="nofollow ugc"`, que quita el premio en los buscadores. Permitir que los lectores denuncien un comentario. Una lista de sitios prohibidos siempre llega tarde, y ninguna comprobación de la forma de una dirección dice si la página detrás es honesta.

---

[Guía](../../../docs/localized/README.es.md) · [Volver al proyecto](../README.es.md)

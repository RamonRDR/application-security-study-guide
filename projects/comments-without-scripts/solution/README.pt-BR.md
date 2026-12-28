# Comentários sem scripts: solução

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Arquivos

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

## Verificação

Abrimos a página no Chromium, no Linux, e enviamos um comentário para cada lugar. O título da aba diz se o script rodou:

```text
what was sent                                              before      after
text    <img src=x onerror="document.title='practice'">    practice    Lake trail
name    Lia onclick=document.title=1, and one click        1           Lake trail
data    </script><script>document.title="practice"...      practice    Lake trail
link    the old comment, and one click                     practice    there is no link
```

Antes da correção, o terceiro comentário também quebrou o filtro para todos: os dados terminavam no meio, e o console dizia `filter is not defined`. Depois dela, um filtro com `I <3` mostra `1 with i <3`.

O verificador encontra 10 problemas no início e nenhum na solução.

## Decisões

**Quatro lugares, quatro defesas.** No texto, basta o escape automático do Jinja, sem `safe`. No atributo ele já escapava, mas não havia aspas, e um espaço terminava o valor. Nos dados, `tojson` escreve `<` como `\u003c`, então o texto não consegue fechar o `script`. No link, nenhum escape ajuda: `javascript:` não tem nenhum caractere especial. Ali é o conteúdo do endereço que decide.

**O link é decidido duas vezes, por uma função.** Quando ele chega, o visitante recebe uma explicação. Quando é mostrado, os comentários antigos também ficam cobertos. Rejeitado: uma migração que limpa o banco. É um bom segundo passo, mas a página confiaria que ela rodou.

**Uma lista do que é aceito.** Os navegadores ignoram uma tabulação dentro de `java script:` e espaços antes dele. Uma lista de começos ruins precisa saber tudo isso. `is_web_address` pede dois esquemas e um host, e recusa espaços e caracteres invisíveis.

**Um arquivo, e não um nonce.** O script é igual para todos, então um arquivo é mais simples: a política nunca muda. O script novo também usa `textContent`. O antigo escrevia a palavra do filtro com `innerHTML`, o quinto lugar, que nenhuma busca por `safe` mostra.

## O que ficou de fora

Qualquer pessoa consegue encher a página de comentários ou escrever com o nome de outra, porque não há login, limite nem moderação. A política bloqueia o que executa, e não julga o que um comentário diz. A página não tem estilo, e um estilo precisaria de `style-src 'self'` e de um arquivo.

## Extensões

1. Um exemplo de resposta: não de qualquer site. O navegador de cada leitor chamaria um endereço escolhido por um estranho, que descobre quem lê e quando, e pode trocar a foto depois. O serviço poderia receber a foto, como no projeto dos documentos, e mostrá-la com `img-src 'self'`. Até lá, o link basta.
2. Nós tentamos. Os scripts e o `onerror` não rodam, e o Chromium escreve `Executing inline script violates the following Content Security Policy directive` no console. O HTML ainda aparece: texto em negrito, um título falso ou um link com qualquer texto. A política é uma rede, e não um motivo para manter `safe`.
3. Mostrar o host ao lado do link, para o leitor ver aonde ele vai. Marcá-lo com `rel="nofollow ugc"`, que tira o prêmio nos buscadores. Deixar os leitores denunciarem um comentário. Uma lista de sites proibidos está sempre atrasada, e nenhuma conferência da forma de um endereço diz se a página atrás dele é honesta.

---

[Guia](../../../docs/localized/README.pt-BR.md) · [Voltar para o projeto](../README.pt-BR.md)

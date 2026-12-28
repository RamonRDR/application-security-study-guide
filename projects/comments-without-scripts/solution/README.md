# Comments without Scripts: solution

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Files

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

## Verification

We opened the page in Chromium, on Linux, and sent one comment for each place. The title of the tab says if the script ran:

```text
what was sent                                              before      after
text    <img src=x onerror="document.title='practice'">    practice    Lake trail
name    Lia onclick=document.title=1, and one click        1           Lake trail
data    </script><script>document.title="practice"...      practice    Lake trail
link    the old comment, and one click                     practice    there is no link
```

Before the correction, the third comment also broke the filter for everyone: the data ended in the middle, and the console said `filter is not defined`. After it, a filter with `I <3` shows `1 with i <3`.

The checker finds 10 problems in the start and none in the solution.

## Decisions

**Four places, four defenses.** In the text, the automatic escape of Jinja is enough, without `safe`. In the attribute it was already escaping, but there were no quotes, and a space ended the value. In the data, `tojson` writes `<` as `\u003c`, so the text cannot close the `script`. In the link, no escape helps: `javascript:` has no special character. There the content of the address decides.

**The link is decided twice, by one function.** When it arrives, the visitor receives an explanation. When it is shown, the old comments are also covered. Rejected: a migration that cleans the database. It is a good second step, but the page would trust that it ran.

**A list of what is accepted.** Browsers ignore a tab inside `java script:` and spaces before it. A list of bad beginnings has to know all of this. `is_web_address` asks for two schemes and a host, and refuses spaces and invisible characters.

**A file, and not a nonce.** The script is equal for everyone, so a file is simpler: the policy never changes. The new script also uses `textContent`. The old one wrote the word of the filter with `innerHTML`, the fifth place, which no search for `safe` shows.

## What was left out

Anyone can fill the page with comments or write under the name of another person, because there is no login, no limit and no moderation. The policy blocks what runs, and does not judge what a comment says. The page has no style, and one would need `style-src 'self'` and a file.

## Extensions

1. An example of answer: not from any site. The browser of each reader would call an address chosen by a stranger, who learns who reads and when, and can change the photo later. The service could receive the photo, as in the project of the documents, and show it with `img-src 'self'`. Until then, the link is enough.
2. We tried it. The scripts and the `onerror` do not run, and Chromium writes `Executing inline script violates the following Content Security Policy directive` in the console. The HTML still appears: bold text, a false title, or a link with any text. The policy is a net, and not a reason to keep `safe`.
3. Show the host beside the link, so that the reader sees where it goes. Mark it with `rel="nofollow ugc"`, which takes away the prize in the search engines. Let the readers report a comment. A list of forbidden sites is always late, and no check of the form of an address says if the page behind it is honest.

---

[Guide](../../../README.md) · [Back to the project](../README.md)

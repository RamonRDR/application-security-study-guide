# Desafios: respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## 1. O preço na requisição

[`app/main.py`](../../practice/m11/the-price-in-the-request/answer/app/main.py)

```diff
@@ -1,5 +1,5 @@
-"""Quotes of a small shop. This service has a defect on purpose."""
+"""Quotes of a small shop."""
 from fastapi import FastAPI, HTTPException
-from pydantic import BaseModel
+from pydantic import BaseModel, Field
 
 # The prices are in cents.
@@ -8,7 +8,7 @@
 
 class Line(BaseModel):
+    # The page of the shop still sends the price. This model leaves it out, so nothing here can use it.
     code: str
-    quantity: int
-    price: int
+    quantity: int = Field(ge=1, le=100)
 
 
@@ -31,4 +31,4 @@
         if line.code not in CATALOG:
             raise HTTPException(422, "Unknown product")
-        total += line.quantity * line.price
+        total += line.quantity * CATALOG[line.code][1]
     return {"total": total}
```

O serviço perguntou ao visitante um fato que ele já tinha. A página mostrava o preço certo, mas a página roda do lado do visitante, e qualquer pessoa pode enviar outro número. A melhor correção não compara os dois preços: ela deixa de ler o da requisição, então nenhuma linha futura pode usá-lo por engano.

A quantidade é diferente, porque só o visitante a conhece. Ali o serviço precisa de uma regra: com uma quantidade negativa, uma linha pagava a outra. Para notar esse tipo de falha, pegue cada campo de uma requisição e pergunte quem deveria decidi-lo.

O verificador não vê o resto do negócio. Ele não sabe se 100 é um bom limite, se duas linhas podem ter o mesmo produto, nem o que acontece quando o catálogo muda entre o orçamento e o pedido.

## 2. O login que sai do site

[`app/main.py`](../../practice/m11/the-login-that-leaves/answer/app/main.py)

```diff
@@ -1,3 +1,4 @@
-"""The site of a public library: the login and the loans of a reader. This service has a defect on purpose."""
+"""The site of a public library: the login and the loans of a reader."""
+import re
 import secrets
 from typing import Annotated
@@ -10,4 +11,6 @@
 CARDS = {"4417": "Marta", "4418": "Jonas"}
 HOME = "/loans"
+# A path of this site: one slash, then anything except another slash. A browser reads "\" as "/" and ignores tabs.
+OUR_PATH = re.compile(r"/(?![/\\])[^\\\x00-\x20\x7f]*")
 PAGES = Environment(autoescape=True)
 LOGIN = PAGES.from_string("""<!doctype html><title>Rowan Library</title>
@@ -18,4 +21,9 @@
 PAGE = PAGES.from_string("""<!doctype html><title>Rowan Library</title>
 <h1>{{ title }}</h1><p>{{ name }}</p>""")
+
+
+def inside(address: str) -> str:
+    """The address, when it is a path of this site. Anything else becomes the first page of a reader."""
+    return address if OUR_PATH.fullmatch(address) else HOME
 
 
@@ -41,5 +49,5 @@
     def login_page(next: str = HOME, session: Annotated[str, Cookie()] = "") -> Response:
         if session in sessions:
-            return RedirectResponse(next, 303)
+            return RedirectResponse(inside(next), 303)
         return HTMLResponse(LOGIN.render(next=next))
 
@@ -50,5 +58,5 @@
         session = secrets.token_urlsafe(32)
         sessions[session] = card
-        answer = RedirectResponse(next, 303)
+        answer = RedirectResponse(inside(next), 303)
         answer.set_cookie("session", session, httponly=True, samesite="lax")
         return answer
```

Isto é um redirecionamento aberto. O link começa com o endereço verdadeiro da biblioteca, então um leitor cuidadoso confia nele, e o próprio site entrega o leitor a outra pessoa. Você nota isso procurando toda resposta com um `Location` que vem de uma requisição.

Pedir só uma barra no começo falha, porque `//other-site.example` é o endereço de outro host. Procurar `://` falha nos dois sentidos: deixa esse passar e recusa uma página boa que tem um endereço na query. A resposta descreve a forma aceita: uma barra, e depois nenhuma segunda barra, barra invertida ou espaço. A mesma função atende os dois lugares.

O verificador lê o cabeçalho como um navegador faz, mas não é um navegador. Ele também não sabe se algum caminho da biblioteca manda o leitor para fora por conta própria.

## 3. O diário que sabe as senhas

[`app/diary.py`](../../practice/m11/the-diary-that-knows-passwords/answer/app/diary.py)

```diff
@@ -1,3 +1,3 @@
-"""The diary of the requests: one line of JSON for each one. This file has defects on purpose."""
+"""The diary of the requests: one line of JSON for each one. It chooses facts, and never copies what a visitor sent."""
 import json
 from pathlib import Path
@@ -9,11 +9,12 @@
     line = {
         "method": request.method,
-        "url": str(request.url),
+        # The address as the code has it, "/invitations/{code}": the real one has the code, and maybe a query.
+        "route": getattr(request.scope.get("route"), "path", None),
         "status": status,
         "person": person,
-        "headers": dict(request.headers),
-        "body": body.decode("utf-8", "replace"),
-        "problems": getattr(request.state, "problems", []),
+        "size": len(body),
+        # Only the place of each problem. The error of Pydantic also has the value that was refused.
+        "problems": [".".join(map(str, problem["loc"])) for problem in getattr(request.state, "problems", [])],
     }
     with (folder / "requests.jsonl").open("a", encoding="utf-8") as file:
-        file.write(json.dumps(line, default=str) + "\n")
+        file.write(json.dumps(line) + "\n")
```

O diário copiava o que chegava, então tinha tudo o que um visitante envia em segredo. Quatro lugares tinham um: o corpo, o cabeçalho com o token, o endereço com o código de um convite, e o erro do formulário, porque o Pydantic guarda o valor recusado ao lado do motivo. Uma lista de nomes para esconder deixaria passar os dois últimos, e também o próximo campo.

A resposta inverte a pergunta. Ela escolhe alguns fatos que ajudam o suporte e monta a linha com eles. A rota é tão útil quanto o endereço, e não tem código.

Você nota essa falha fazendo uma requisição de cada tipo e procurando no arquivo o que digitou. O verificador faz o mesmo só com este arquivo. Ele não vê o log do servidor web, que costuma escrever o endereço inteiro, nem as linhas das noites passadas: essas precisam ser apagadas, e os tokens nelas, encerrados.

## 4. A planilha que calcula sozinha

[`app/sheet.py`](../../practice/m11/the-sheet-that-calculates/answer/app/sheet.py)

```diff
@@ -1,8 +1,20 @@
-"""Writes a CSV file that people open in a spreadsheet. This file has defects on purpose."""
+"""Writes a CSV file that people open in a spreadsheet."""
+import csv
+import io
+
+# A spreadsheet reads a cell that begins with one of these as a formula.
+FORMULA = ("=", "+", "-", "@", "\t", "\r", "\n")
+
+
+def as_text(cell: str | int) -> str | int:
+    """A text never becomes a formula. A number was written by our own code, so "-2" stays a number."""
+    return "'" + cell if isinstance(cell, str) and cell.startswith(FORMULA) else cell
 
 
 def make_sheet(columns: list[str], rows: list[list[str | int]]) -> str:
-    lines = [",".join(columns)]
-    for row in rows:
-        lines.append(",".join(str(cell) for cell in row))
-    return "\r\n".join(lines) + "\r\n"
+    file = io.StringIO(newline="")
+    # The module puts quotes around commas, quotes and line breaks, so a text cannot begin another cell.
+    writer = csv.writer(file)
+    writer.writerow(columns)
+    writer.writerows([as_text(cell) for cell in row] for row in rows)
+    return file.getvalue()
```

Um arquivo CSV parece só dados, mas a planilha é um interpretador, e uma célula que começa com um sinal de igual é um comando. Uma fórmula pode fazer mais do que uma soma: pode ler outras células e colocá-las em um link. O arquivo também juntava as células à mão, então uma vírgula em uma nota bastava para começar uma célula nova, e só conferir o primeiro caractere não ajudaria.

O módulo `csv` resolve os limites das células, e uma função resolve o começo do texto. Os dois trabalham quando o arquivo é escrito, porque só o arquivo é lido por uma planilha.

O verificador não abre uma planilha. A [OWASP](https://community.owasp.org/attacks/CSV_Injection) avisa que nenhuma forma é segura em todos os programas: o apóstrofo pode sumir quando o arquivo é salvo de novo, alguns idiomas usam ponto e vírgula entre as células, e alguns aceitam versões largas dos mesmos sinais.

## 5. Um cupom, dois pedidos

[`app/main.py`](../../practice/m11/one-coupon-two-orders/answer/app/main.py)

```diff
@@ -1,3 +1,3 @@
-"""The orders of a tea shop, with coupons. This service has a defect on purpose."""
+"""The orders of a tea shop, with coupons."""
 import sqlite3
 from collections.abc import Callable, Iterator
@@ -56,5 +56,8 @@
         with database(folder) as db:
             if new.coupon is not None:
-                db.execute("UPDATE coupons SET used = 1 WHERE code = ?", (new.coupon,))
+                # The check above is only a quick answer. This line decides, because the database does it in one step.
+                taken = db.execute("UPDATE coupons SET used = 1 WHERE code = ? AND used = 0", (new.coupon,))
+                if taken.rowcount != 1:
+                    raise HTTPException(409, "This coupon is not valid")
             number = db.execute("INSERT INTO orders (person, coupon, total) VALUES (?, ?, ?)",
                                 (new.person, new.coupon, total)).lastrowid
```

O serviço lia "não usado", esperava dois segundos e depois escrevia "usado". Nesse tempo, o fato que ele tinha lido deixou de ser verdade. A espera deixa o problema fácil de ver, mas ele existe sem ela também. Você o nota procurando uma decisão e uma mudança em dois passos.

A resposta decide dentro da mudança: o `UPDATE` só toca em um cupom que não foi usado, e `rowcount` diz quem chegou primeiro. O pedido é salvo na mesma transação, então uma recusa não salva nada. A primeira conferência fica só como uma resposta rápida.

Outras duas correções parecem certas. Marcar o cupom antes da espera faz perdê-lo quando o parceiro está fora do ar. Uma trava em volta de tudo faz a loja inteira esperar por um cliente. O verificador ordena duas requisições no momento ruim exato, e não prova o que acontece com muitos processos sob uma carga real.

## 6. Meio login

[`app/main.py`](../../practice/m11/half-a-login/answer/app/main.py)

```diff
@@ -1,3 +1,3 @@
-"""The accounts of a savings bank, with a login in two steps. This service has defects on purpose."""
+"""The accounts of a savings bank, with a login in two steps."""
 import hashlib
 import secrets
@@ -27,5 +27,4 @@
 
 class Code(BaseModel):
-    person: str
     code: str
 
@@ -41,15 +40,26 @@
 def create_app(send: Callable[[str, str], None] = print_code) -> FastAPI:
     app = FastAPI()
-    sessions: dict[str, dict[str, str | int | bool]] = {}
-    codes: dict[str, str] = {}
+    # Two places for two different things. A half login is not a session, so no function can take it for one.
+    sessions: dict[str, str] = {}
+    waiting: dict[str, dict[str, str]] = {}
+    tries: dict[str, int] = {}
     emails = {person: person + "@bank.example" for person in PASSWORDS}
 
-    def session_of(authorization: Annotated[str, Header()] = "") -> dict[str, str | int | bool]:
-        session = sessions.get(authorization.removeprefix("Bearer "))
-        if session is None:
+    def token_of(authorization: Annotated[str, Header()] = "") -> str:
+        return authorization.removeprefix("Bearer ")
+
+    Token = Annotated[str, Depends(token_of)]
+
+    def person_of(token: Token) -> str:
+        if token not in sessions:
             raise HTTPException(401, "Log in first")
-        return session
+        return sessions[token]
 
-    Session = Annotated[dict[str, str | int | bool], Depends(session_of)]
+    Person = Annotated[str, Depends(person_of)]
+
+    def start_session(person: str) -> dict[str, str]:
+        token = secrets.token_urlsafe(32)
+        sessions[token] = person
+        return {"token": token, "next": "done"}
 
     @app.post("/login")
@@ -57,38 +67,36 @@
         if not secrets.compare_digest(PASSWORDS.get(form.person, b""), scramble(form.password)):
             raise HTTPException(401, "Wrong name or password")
-        token = secrets.token_urlsafe(32)
-        complete = form.person not in TWO_STEPS
-        sessions[token] = {"person": form.person, "complete": complete, "tries": 0}
-        if not complete:
-            codes[form.person] = f"{secrets.randbelow(10 ** 6):06}"
-            send(form.person, codes[form.person])
-        return {"token": token, "next": "done" if complete else "code"}
+        if form.person not in TWO_STEPS:
+            return start_session(form.person)
+        token, code = secrets.token_urlsafe(32), f"{secrets.randbelow(10 ** 6):06}"
+        waiting[token], tries[token] = {"person": form.person, "code": code}, 0
+        send(form.person, code)
+        return {"token": token, "next": "code"}
 
     @app.post("/login/code")
-    def second_step(form: Code, session: Session, authorization: Annotated[str, Header()] = "") -> dict[str, str]:
-        token = authorization.removeprefix("Bearer ")
-        session["tries"] = int(session["tries"]) + 1
-        if not secrets.compare_digest(codes.get(form.person, "").encode(), form.code.encode()) or not form.code:
-            if session["tries"] == TRIES:
-                del sessions[token]
+    def second_step(form: Code, token: Token) -> dict[str, str]:
+        if token not in waiting:
+            raise HTTPException(401, "Log in first")
+        # The person and the code come from the first step, and never from this request.
+        half = waiting[token]
+        tries[token] += 1
+        right = secrets.compare_digest(half["code"].encode(), form.code.encode())
+        if right or tries[token] == TRIES:
+            del waiting[token], tries[token]
+        if not right:
             raise HTTPException(401, "Wrong code")
-        del codes[form.person]
-        session["complete"] = True
-        return {"token": token, "next": "done"}
+        return start_session(half["person"])
 
     @app.get("/account")
-    def account(session: Session) -> dict[str, str | int]:
-        if not session["complete"]:
-            raise HTTPException(401, "Type the code first")
-        person = str(session["person"])
+    def account(person: Person) -> dict[str, str | int]:
         return {"person": person, "email": emails[person], "balance": 125000}
 
     @app.get("/movements")
-    def movements(session: Session) -> list[dict[str, str | int]]:
-        return [{"person": str(session["person"]), "text": "Salary", "amount": 210000}]
+    def movements(person: Person) -> list[dict[str, str | int]]:
+        return [{"person": person, "text": "Salary", "amount": 210000}]
 
     @app.post("/email")
-    def change_email(form: Email, session: Session) -> dict[str, str]:
-        emails[str(session["person"])] = form.email
+    def change_email(form: Email, person: Person) -> dict[str, str]:
+        emails[person] = form.email
         return {"email": form.email}
 
```

A primeira etapa criava uma sessão com uma marca, "não completa", e cada função precisava lembrar de olhar para ela. Uma de três olhava. A segunda etapa também lia o nome da requisição, então alguém com a senha de uma pessoa podia terminar o login com o código de outra conta.

Acrescentar as conferências que faltam passa na maioria dos testes, e a próxima função vai esquecer de novo. A resposta remove a meia sessão: um login que espera um código mora em outro lugar, e a função que encontra a pessoa não consegue vê-lo. O nome e o código vêm de lá, e o token novo só aparece no fim.

Você nota essa falha usando o token da primeira etapa em todos os endereços, não só na primeira página. O verificador não mede o tempo: aqui um login espera para sempre pelo código, e um serviço real dá a ele alguns minutos e também conta as senhas erradas.

## 7. Um endereço que qualquer um escreve

[`app/address.py`](../../practice/m11/an-address-anyone-can-write/answer/app/address.py)

```diff
@@ -1,8 +1,17 @@
-"""Finds the address of the visitor. This file has a defect on purpose."""
+"""Finds the address of the visitor."""
+from ipaddress import ip_address
 
 
 def visitor(peer: str, forwarded: list[str], proxies: frozenset[str]) -> str:
     """`peer` opened the connection. `forwarded` has the lines of the header X-Forwarded-For. `proxies` are our own machines."""
-    if forwarded:
-        return forwarded[0].split(",")[0].strip()
+    if peer not in proxies:
+        return peer  # Nobody that we know wrote the header.
+    # Each proxy adds at the end the address that it saw. From the right, the first one that is not ours is the visitor.
+    for text in reversed(",".join(forwarded).split(",")):
+        try:
+            address = str(ip_address(text.strip()))
+        except ValueError:
+            return peer
+        if address not in proxies:
+            return address
     return peer
```

O serviço acreditava no primeiro endereço do cabeçalho, que é a parte que o visitante escreve. Cada requisição tinha um novo, e assim um limite novo. O código funcionava em todos os casos honestos, porque um visitante honesto não envia o cabeçalho, e então o primeiro endereço também é o último.

A resposta pergunta quem escreveu cada parte. A conexão não pode ser escrita à mão, e cada proxy nosso acrescenta um endereço no fim. Por isso a leitura vem da direita, e para no primeiro que não é nosso. A [MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Forwarded-For) descreve isso e a opção de contar os proxies.

O verificador não vê a produção. Se alguém pode chegar ao serviço sem passar por um proxy, ou se a lista na configuração está velha, o resultado volta a ser errado. E um endereço não é uma pessoa: uma escola pode dividir um, e um atacante pode ter muitos.

## 8. O boletim de outra pessoa

[`app/main.py`](../../practice/m11/the-report-of-someone-else/answer/app/main.py)

```diff
@@ -1,3 +1,3 @@
-"""The reports and the calendar of a music school. This service has defects on purpose."""
+"""The reports and the calendar of a music school."""
 import secrets
 import time
@@ -5,5 +5,5 @@
 from typing import Annotated
 
-from fastapi import FastAPI, Header, HTTPException, Request
+from fastapi import FastAPI, Header, HTTPException
 from fastapi.responses import JSONResponse, Response
 from pydantic import BaseModel, Field
@@ -40,31 +40,27 @@
         return person
 
-    @app.middleware("http")
-    async def fast_pages(request: Request, call_next) -> Response:
-        """The same page is not calculated twice."""
-        if request.method != "GET":
-            return await call_next(request)
-        kept = cache.get(request.url.path)
-        if kept is None:
-            answer = await call_next(request)
-            body = b"".join([part async for part in answer.body_iterator])
-            if answer.status_code != 200:
-                return Response(body, answer.status_code, media_type="application/json")
-            cache.put(request.url.path, body)
-            kept = body
-        return Response(kept, media_type="application/json", headers={"Cache-Control": "public, max-age=60"})
-
+    # The cache is used inside each function, after the login, by who knows what the answer depends on.
     @app.get("/calendar")
-    def calendar(month: Annotated[int, Field(ge=1, le=12)] = 1) -> dict[str, int | str]:
-        calculating("calendar")
-        return {"month": month, "concert": f"Day {month + 10}"}
+    def calendar(answer: Response, month: Annotated[int, Field(ge=1, le=12)] = 1) -> dict[str, int | str]:
+        key = ("calendar", month)
+        if cache.get(key) is None:
+            calculating("calendar")
+            cache.put(key, {"month": month, "concert": f"Day {month + 10}"})
+        answer.headers["Cache-Control"] = "public, max-age=60"
+        return cache.get(key)
 
     @app.get("/reports/{term}")
-    def report(term: Annotated[int, Field(ge=1, le=3)], authorization: Annotated[str, Header()] = "") -> dict[str, str | int | list[int]]:
+    def report(answer: Response, term: Annotated[int, Field(ge=1, le=3)],
+               authorization: Annotated[str, Header()] = "") -> dict[str, str | int | list[int]]:
         person = person_of(authorization)
         if person not in STUDENTS:
             raise HTTPException(404, "Only students have a report")
-        calculating("report")
-        return {"student": person, "term": term, "marks": marks[person, term]}
+        key = ("report", person, term)
+        if cache.get(key) is None:
+            calculating("report")
+            cache.put(key, {"student": person, "term": term, "marks": list(marks[person, term])})
+        # No browser and no machine on the way keeps a copy.
+        answer.headers["Cache-Control"] = "no-store"
+        return cache.get(key)
 
     @app.post("/marks", status_code=201)
@@ -75,5 +71,5 @@
             raise HTTPException(422, "Unknown student")
         marks[new.student, new.term].append(new.mark)
-        cache.remove(f"/reports/{new.term}")
+        cache.remove(("report", new.student, new.term))
         return JSONResponse({"student": new.student}, 201)
 
```

O cache respondia antes de o login ser conferido, e a chave dele era só o caminho. Duas perguntas diferentes, "o boletim de Lucia" e "o boletim de Pavel", tinham o mesmo nome. O cabeçalho piorava tudo: `public` permitia que uma máquina entre a escola e os alunos guardasse uma página privada. A query também faltava, então fevereiro mostrava janeiro.

A chave precisa ter tudo o que muda a resposta, e a conferência de quem pede precisa vir antes do cache. A resposta leva o cache para dentro de cada função, porque só a função sabe de que depende o seu resultado. Desligar o cache corrige a falha e traz de volta os dois segundos.

Você nota isso pedindo a mesma página como duas pessoas, uma depois da outra, e então sem login. O verificador não vê um cache fora do serviço, nem o que ficou nos navegadores que já receberam a página errada.

## 9. Uma assinatura, dois sentidos

[`app/signing.py`](../../practice/m11/one-signature-two-meanings/answer/app/signing.py)

```diff
@@ -1,9 +1,12 @@
-"""Signs the values of a link. This file has defects on purpose."""
+"""Signs the values of a link."""
 import hashlib
 import hmac
+import json
 
 
 def sign(key: bytes, kind: str, values: list[str | int]) -> str:
-    text = "".join(str(value) for value in values)
+    # JSON marks where each value begins and ends, and writes a quote inside a value in another way.
+    # So two different lists never give the same text. The kind is signed too: a gift is not an invitation.
+    text = json.dumps([kind, *values])
     return hmac.new(key, text.encode(), hashlib.sha256).hexdigest()
 
```

Um HMAC protege uma fila de bytes, e nada mais. O serviço juntava os campos sem um limite, então `For seat 9` com 50 e `For seat ` com 950 davam os mesmos bytes, e a mesma assinatura correta. O tipo também ficava de fora, então uma assinatura tinha duas leituras.

Um separador só muda o problema de lugar, porque o visitante pode digitar o separador. Aspas escritas à mão falham do mesmo jeito. O texto precisa de uma forma em que duas listas diferentes nunca pareçam iguais. O JSON tem isso, já que ele muda as aspas que estão dentro de um valor. O tamanho antes de cada valor também funciona. Depois, o tipo entra como o primeiro valor.

Você nota isso perguntando quais outros valores dariam o mesmo texto assinado. O verificador tenta muitas marcas, e não todas. Ele também não pede o que ainda falta a esses links: uma data de validade e um uso só.

## 10. A exportação de ontem

[`app/main.py`](../../practice/m11/the-export-of-yesterday/answer/app/main.py)

```diff
@@ -1,3 +1,3 @@
-"""The projects of a construction company, with exports that are prepared later. This service has defects on purpose."""
+"""The projects of a construction company, with exports that are prepared later."""
 import csv
 import io
@@ -67,7 +67,7 @@
     @app.post("/projects/{project}/exports", status_code=202)
     def ask(project: str, person: Person) -> dict[str, str]:
-        role = role_in(project, person)
+        role_in(project, person)
         number = secrets.token_urlsafe(16)
-        exports[number] = {"project": project, "person": person, "costs": role == "manager", "status": "waiting", "file": ""}
+        exports[number] = {"project": project, "person": person, "costs": False, "status": "waiting", "file": ""}
         return {"id": number}
 
@@ -77,4 +77,10 @@
         for export in list(exports.values()):
             if export["status"] == "waiting":
+                # Time has passed since the request, so the role is the one of this moment.
+                role = members[export["project"]].get(export["person"])
+                if role is None:
+                    export["status"] = "refused"
+                    continue
+                export["costs"] = role == "manager"
                 file = io.StringIO(newline="")
                 writer = csv.writer(file)
@@ -86,17 +92,25 @@
     app.state.prepare = prepare
 
+    def export_of(number: str, person: str) -> dict[str, Any]:
+        """The export, for the person who asked for it and who may still see all that it has."""
+        export = exports.get(number)
+        if export is None or export["person"] != person:
+            raise HTTPException(404, "Unknown export")
+        role = members[export["project"]].get(person)
+        if role is None or export["costs"] and role != "manager":
+            raise HTTPException(404, "Unknown export")
+        return export
+
     @app.get("/exports/{number}")
     def status(number: str, person: Person) -> dict[str, str]:
-        if number not in exports:
-            raise HTTPException(404, "Unknown export")
-        return {"project": exports[number]["project"], "status": exports[number]["status"]}
+        export = export_of(number, person)
+        return {"project": export["project"], "status": export["status"]}
 
     @app.get("/exports/{number}/file")
     def deliver(number: str, person: Person) -> Response:
-        if number not in exports:
-            raise HTTPException(404, "Unknown export")
-        if exports[number]["status"] != "ready":
+        export = export_of(number, person)
+        if export["status"] != "ready":
             raise HTTPException(409, "Not ready")
-        return Response(exports[number]["file"], media_type="text/csv", headers={"Content-Disposition": 'attachment; filename="tasks.csv"'})
+        return Response(export["file"], media_type="text/csv", headers={"Content-Disposition": 'attachment; filename="tasks.csv"'})
 
     return app
```

A permissão era conferida no balcão e nunca mais. O trabalho tinha três momentos, o pedido, a preparação e a entrega, e o serviço tratava a resposta do primeiro como um fato que dura. Entre eles, uma pessoa pode sair ou mudar de papel. O número longo da exportação parecia uma proteção, e só diz que ninguém o adivinha: um link em um email antigo ainda o tem.

A resposta pergunta de novo em cada momento. A preparação usa o papel de agora, e anota se o arquivo tem custos. A entrega compara esse fato com o papel de agora, por uma função que atende os dois endereços.

Você nota isso desenhando o tempo entre a conferência e o uso. O verificador não consegue ver os arquivos que já foram baixados. Ele também não pergunta quanto tempo um arquivo vive: apagá-lo depois de um dia deixa essa questão inteira menor.

## 11. Testes que não notam nada

[`tests/test_access.py`](../../practice/m11/tests-that-notice-nothing/answer/tests/test_access.py)

```diff
@@ -1,27 +1,47 @@
-"""Who may see and change the records of the clinic. All these tests pass, and they notice almost nothing, on purpose."""
+"""Who may see and change the records of the clinic."""
 import pytest
 
-
-def test_a_visitor_without_a_login_sees_nothing(ask):
-    assert ask(None, "GET", "/animal/1").status_code != 200
+STAFF = ["vera", "remo", "inga"]
 
 
-def test_a_client_does_not_see_the_animal_of_another(ask):
+def treatments(ask, number):
+    """What the clinic has now, read by someone who always may."""
+    return ask("vera", "GET", f"/animals/{number}").json()["treatments"]
+
+
+@pytest.mark.parametrize("person", [None, "nobody"])
+@pytest.mark.parametrize("method, path, values", [("GET", "/animals", {}), ("GET", "/animals/1", {}),
+                                                  ("POST", "/animals/1/treatments", {"text": "Bath"})])
+def test_a_visitor_without_a_login_sees_nothing(ask, person, method, path, values):
+    assert ask(person, method, path, **values).status_code == 401
+
+
+def test_a_client_sees_their_animal_and_not_the_one_of_another(ask):
+    assert ask("carl", "GET", "/animals/1").json()["name"] == "Pipa"
     answer = ask("carl", "GET", "/animals/2")
-    if answer.status_code == 404:
-        assert "Bolt" not in answer.text
+    assert answer.status_code == 404
+    assert "Bolt" not in answer.text
 
 
 def test_the_list_of_a_client_has_only_their_animals(ask):
-    names = [animal["name"] for animal in ask("carl", "GET", "/animals").json()]
-    assert "Pipa" in names
+    assert [animal["name"] for animal in ask("carl", "GET", "/animals").json()] == ["Pipa"]
+    assert [animal["name"] for animal in ask("dora", "GET", "/animals").json()] == ["Bolt"]
 
 
-@pytest.mark.parametrize("person", ["remo", "carl"])
-def test_only_a_vet_writes_treatments(ask, person):
-    answer = ask(person, "POST", "/animals/1/treatments", note="Ready to go home")
-    assert answer.status_code >= 400
+@pytest.mark.parametrize("person", STAFF)
+def test_who_works_in_the_clinic_sees_every_animal(ask, person):
+    assert [animal["name"] for animal in ask(person, "GET", "/animals").json()] == ["Pipa", "Bolt"]
+    assert ask(person, "GET", "/animals/2").status_code == 200
+
+
+# Every role except the vet, and not only the first one that we remember. The status and the effect are both checked.
+@pytest.mark.parametrize("person, number, status", [("remo", 1, 403), ("inga", 1, 403), ("carl", 1, 403), ("carl", 2, 404)])
+def test_only_a_vet_writes_treatments(ask, person, number, status):
+    before = treatments(ask, number)
+    assert ask(person, "POST", f"/animals/{number}/treatments", text="Ready to go home").status_code == status
+    assert treatments(ask, number) == before
 
 
 def test_the_vet_writes_a_treatment(ask):
-    assert ask("vera", "POST", "/animals/1/treatments", text="Bath")
+    assert ask("vera", "POST", "/animals/1/treatments", text="Bath").status_code == 201
+    assert treatments(ask, 1) == ["Vaccine", "Bath"]
```

Cada teste antigo tinha um bom nome e um jeito de passar sem prová-lo. Um usava `/animal/1`, um endereço que não existe, e aceitava qualquer coisa exceto 200. Um tinha a conferência dentro de um `if`. Um perguntava se o animal certo estava na lista, e não se o errado estava fora. Um enviava o campo `note`, então a recusa era sobre o formulário e não sobre o papel. O último nunca olhava para a resposta.

O conserto diz o status exato, olha o efeito como outra pessoa, e tenta todos os papéis, porque uma regra como "a recepção não" deixa a estagiária entrar. Ele também prova que a veterinária ainda consegue escrever.

O jeito de confiar em um teste é quebrar o código e vê-lo falhar. O verificador faz isso com seis erros só. Uma ferramenta de teste de mutação faz isso com muitos mais, e ainda não conhece uma regra que ninguém escreveu.

## 12. Muitas portas, uma chave

[`rule.py`](../../practice/m11/many-doors-one-key/answer/rule.py)

```diff
@@ -1,3 +1,3 @@
-"""Finds one password tried against many names, in the log of a login. This file has parts missing on purpose.
+"""Finds one password tried against many names, in the log of a login.
 
     python rule.py office.jsonl attack.jsonl
@@ -8,4 +8,5 @@
 import sys
 from collections import defaultdict
+from datetime import datetime
 from pathlib import Path
 
@@ -15,12 +16,44 @@
 
 
+def moment(event: dict) -> float:
+    return datetime.fromisoformat(event["at"]).timestamp()
+
+
+def without_success(events: list[dict]) -> list[dict]:
+    """The refusals of people who did not enter from this address soon after. The others were typing mistakes."""
+    entered = defaultdict(list)
+    for event in events:
+        if event["event"] == "accepted":
+            entered[event["who"]].append(moment(event))
+    return [event for event in events if event["event"] == "refused"
+            and not any(0 <= time - moment(event) <= MISTAKE for time in entered[event["who"]])]
+
+
+def busiest(refusals: list[dict]) -> tuple[set[str | None], float]:
+    """The largest group of names in any window of 30 minutes, and when that window begins."""
+    best: tuple[set[str | None], float] = (set(), 0)
+    for first in refusals:
+        start = moment(first)
+        names = {event["who"] for event in refusals if 0 <= moment(event) - start <= WINDOW}
+        if len(names) > len(best[0]):
+            best = names, start
+    return best
+
+
 def find(events: list[dict]) -> list[dict]:
     """One alert for each address: {"address": ..., "names": [...], "entered": [...]}."""
-    refused = defaultdict(set)
-    for event in events:
-        if event["event"] == "refused":
-            refused[event["from"]].add(str(event["who"]))
-    return [{"address": address, "names": sorted(names), "entered": []}
-            for address, names in sorted(refused.items()) if len(names) >= NAMES]
+    by_address = defaultdict(list)
+    for event in sorted(events, key=moment):
+        by_address[event["from"]].append(event)
+    alerts = []
+    for address, group in sorted(by_address.items()):
+        names, start = busiest(without_success(group))
+        if len(names) < NAMES:
+            continue
+        accepted = [event for event in group if event["event"] == "accepted"]
+        before = {event["who"] for event in accepted if moment(event) < start}
+        entered = {event["who"] for event in accepted if moment(event) >= start} - before
+        alerts.append({"address": address, "names": sorted(name for name in names if name is not None), "entered": sorted(entered)})
+    return alerts
 
 
```

A regra antiga contava nomes recusados, e um escritório cheio tem muitos. O que separa as duas histórias é o fim: uma pessoa honesta digita de novo e entra, e o atacante vai para o próximo nome. Então a regra tira as recusas com final feliz, e só depois conta.

O tempo também importa. Meias horas fixas cortam um ataque lento em dois, e uma regra sem tempo soma os erros de uma semana inteira. `entered` é a parte mais útil do alerta, porque diz qual conta olhar primeiro.

Você julga uma regra assim com dois arquivos, um que precisa tocar e um que não pode. O verificador não vê um ataque que usa muitos endereços, nem um mais lento do que o seu período. Os dois precisam de outra história, como as recusas do serviço inteiro comparadas com um dia normal. A resposta também compara todas as recusas de um endereço entre si, o que é lento para um log muito grande.

---

[Guia](../../docs/localized/README.pt-BR.md) · [Voltar para os enunciados](../../challenges/README.pt-BR.md)

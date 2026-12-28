# Serviço de recuperação de senha: solução

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Arquivos

`ask` só escreve o nome em uma fila. `deliver` decide tudo sobre a pessoa, depois da resposta.

[`app/database.py`](../../../practice/m09/password-reset-service/answer/app/database.py)

```diff
@@ -1,3 +1,3 @@
-"""The database and its invented people. This file has parts missing on purpose: the tables of the reset."""
+"""The database and its invented people."""
 import sqlite3
 from collections.abc import Iterator
@@ -12,4 +12,8 @@
 CREATE TABLE people (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, password TEXT NOT NULL);
 CREATE TABLE sessions (token TEXT PRIMARY KEY, person INTEGER NOT NULL REFERENCES people);
+-- The names that somebody typed, until the work after the answer looks at them.
+CREATE TABLE asked (name TEXT NOT NULL);
+CREATE TABLE links (hash TEXT PRIMARY KEY, person INTEGER NOT NULL REFERENCES people, expires REAL NOT NULL);
+CREATE TABLE wrong_links (address TEXT NOT NULL, at REAL NOT NULL);
 """
 # Passwords only for practice.
```

[`app/reset.py`](../../../practice/m09/password-reset-service/answer/app/reset.py)

```diff
@@ -1,3 +1,9 @@
-"""The password reset. Its parts are missing on purpose: write them."""
+"""The password reset: a link that lasts little, works once and never reaches the database.
+
+A new request does not cancel the links that were already sent. Otherwise anyone who knows a name could cancel
+the link of its owner again and again.
+"""
+import hashlib
+import secrets
 import sqlite3
 
@@ -5,7 +11,12 @@
 from pydantic import BaseModel, Field
 
-from app import database
+from app import database, passwords
 from app.database import Database
 from app.outbox import Outbox
+
+LASTS = 30 * 60
+# The links that still work are the ones that count. So who receives no new link always has one that works.
+MOST_LINKS = 3
+MOST_WRONG, WINDOW = 10, 15 * 60
 
 router = APIRouter()
@@ -17,11 +28,41 @@
 
 
+class Link(BaseModel):
+    token: str = Field(max_length=100)
+
+
+class NewPassword(Link):
+    password: str = Field(min_length=passwords.SHORTEST, max_length=200)
+
+
+def hashed(token: str) -> str:
+    # The token has 256 random bits, so a fast hash is enough. A password needs a slow one.
+    return hashlib.sha256(token.encode()).hexdigest()
+
+
 def ask(db: sqlite3.Connection, name: str) -> None:
-    """Write down that somebody asked for a link. Every name causes the same work."""
-    raise HTTPException(501, "Not written yet")
+    """Write down that somebody asked for a link. It does not look for the name, so every name causes the same work."""
+    db.execute("INSERT INTO asked (name) VALUES (?)", (name,))
+    db.commit()
 
 
 def deliver(db: sqlite3.Connection, outbox: Outbox, now: float) -> None:
     """Send the links that were asked for. It runs after the answer, so nobody can measure it."""
+    asked = [row["name"] for row in db.execute("DELETE FROM asked RETURNING name").fetchall()]
+    db.execute("DELETE FROM links WHERE expires <= ?", (now,))
+    messages = []
+    for name in asked:
+        person = db.execute("SELECT id FROM people WHERE name = ?", (name,)).fetchone()
+        if person is None:
+            continue
+        if db.execute("SELECT COUNT(*) FROM links WHERE person = ?", (person["id"],)).fetchone()[0] >= MOST_LINKS:
+            continue
+        token = secrets.token_urlsafe(32)
+        db.execute("INSERT INTO links (hash, person, expires) VALUES (?, ?, ?)", (hashed(token), person["id"], now + LASTS))
+        messages.append((name, token))
+    # First saved, then sent: a link that arrives always works.
+    db.commit()
+    for name, token in messages:
+        outbox.send_link(name, token)
 
 
@@ -35,4 +76,22 @@
 
 
+def person_of(request: Request, db: sqlite3.Connection, token: str) -> sqlite3.Row:
+    """The person and the end of this link. A wrong one is counted for the address that sent it, and never for a person."""
+    now, address = request.app.state.clock(), request.client.host if request.client else ""
+    db.execute("DELETE FROM wrong_links WHERE at <= ?", (now - WINDOW,))
+    wrong, first = db.execute("SELECT COUNT(*), MIN(at) FROM wrong_links WHERE address = ?", (address,)).fetchone()
+    if wrong >= MOST_WRONG:
+        raise HTTPException(429, "Too many wrong links. Wait and try again", {"Retry-After": str(int(first + WINDOW - now) + 1)})
+    found: sqlite3.Row | None = db.execute(
+        "SELECT people.id, name, expires FROM links JOIN people ON person = people.id WHERE hash = ? AND expires > ?",
+        (hashed(token), now)).fetchone()
+    if found is None:
+        db.execute("INSERT INTO wrong_links (address, at) VALUES (?, ?)", (address, now))
+        db.commit()
+        raise HTTPException(400, "Unknown or expired link")
+    db.rollback()
+    return found
+
+
 @router.post("/reset/request", status_code=202)
 def request_link(request: Request, db: Database, body: Name, later: BackgroundTasks) -> dict[str, str]:
@@ -42,3 +101,21 @@
 
 
-# Missing: POST /reset/confirm and POST /reset/password.
+@router.post("/reset/confirm")
+def confirm(request: Request, db: Database, body: Link) -> dict[str, int]:
+    """For the page, before it shows the form. The link still works after this."""
+    return {"seconds": int(person_of(request, db, body.token)["expires"] - request.app.state.clock())}
+
+
+@router.post("/reset/password", status_code=204)
+def change_password(request: Request, db: Database, body: NewPassword) -> None:
+    person = person_of(request, db, body.token)
+    # The slow part comes before the first change, so the database is not locked while it runs.
+    password = passwords.make(body.password, request.app.state.cost)
+    # Deleting and asking in one command: two requests with the same link cannot both pass.
+    if db.execute("DELETE FROM links WHERE hash = ?", (hashed(body.token),)).rowcount != 1:
+        raise HTTPException(400, "Unknown or expired link")
+    db.execute("DELETE FROM links WHERE person = ?", (person["id"],))
+    db.execute("DELETE FROM sessions WHERE person = ?", (person["id"],))
+    db.execute("UPDATE people SET password = ? WHERE id = ?", (password, person["id"]))
+    db.commit()
+    request.app.state.outbox.send_warning(person["name"])
```

## Verificação

Executamos a solução no Linux. Os dois nomes recebem o mesmo, e só uma mensagem sai:

```text
POST /reset/request {"name":"ines"}      202 {"message":"If this name exists, a link is on its way"}
POST /reset/request {"name":"nobody"}    202 {"message":"If this name exists, a link is on its way"}
outbox: {"to": "ines", "kind": "reset", "link": "http://127.0.0.1:8010/reset#SQ6k_brPZ_..."}
```

Depois o link, nesta ordem: uma olhada, uma senha curta, uma boa e a mesma requisição de novo:

```text
POST /reset/confirm     200 {"seconds":1799}
POST /reset/password    422
POST /reset/password    204
POST /reset/password    400 {"detail":"Unknown or expired link"}
outbox: {"to": "ines", "kind": "changed"}
```

O verificador encontra 18 problemas no início, porque nada está escrito, e nenhum na solução. Vale tentar uma ideia errada: deixar cada link novo cancelar o anterior, como o portal faz. O verificador responde com dois testes, e um deles é `test_who_asks_in_the_name_of_someone_does_not_lock_the_owner_out`.

## Decisões

**Contar os links que funcionam, e não as mensagens.** Um limite como "três mensagens por hora" com links de 30 minutos tem um buraco: um estranho gasta as três no começo, elas vencem, e o dono espera meia hora. Aqui um link conta enquanto funciona. Quando nada mais é enviado, há três links bons na caixa de entrada. Os dois números não podem discordar, porque são as mesmas linhas.

**Um link novo não cancela os antigos.** O portal cancela, em [Recuperação de senha segura](../../../modules/m03/safe-password-reset/README.pt-BR.md), e lá é uma boa escolha: menos códigos ficam abertos. Aqui estranhos pedem em nome de outros, e cada pedido mataria o link em que o dono está prestes a clicar. O preço são até três links abertos, cada um com 256 bits aleatórios.

**Uma fila, e não um trabalho falso.** Outra opção busca a pessoa na hora e, para um nome desconhecido, faz algo que leva o mesmo tempo. É difícil manter igual: a próxima mudança esquece um dos lados. Com a fila, a rota não sabe se o nome existe, então não tem como contar.

**O hash primeiro, o link depois.** O hash da senha é feito antes da primeira mudança, porque é lento e o banco ficaria travado. Depois o `DELETE` decide: de duas requisições simultâneas, só uma encontra a linha. A outra recebe 400 e não muda nada. Enviamos duas ao mesmo tempo 20 vezes, e foi sempre um 204 e um 400.

**Links errados contam por endereço.** Com 256 bits ninguém adivinha, então esse limite não protege o token. Ele protege o serviço de trabalho inútil e dá um sinal a quem observa. Nunca conta para uma pessoa, porque aí um estranho fecharia uma porta de novo.

## O que ficou de fora

Uma caixa de saída real pode falhar. Aqui o link é salvo primeiro e enviado depois, então uma falha deixa um link que ninguém recebeu, e a pessoa precisa pedir de novo. Uma fila real tentaria outra vez. Se o serviço para entre a resposta e `deliver`, o nome espera em `asked` até o próximo pedido. O login não tem limite de tentativas, e a recuperação toda é tão segura quanto a caixa de entrada.

## Extensões

1. A tabela `asked` recebe uma linha para cada um, e cada chamada de `deliver` tem mais nomes para procurar. O tamanho de um nome já é limitado. Acrescente um limite por endereço na frente da rota, igual para todos os nomes, e um limite para o total da fila. Acima dele, a resposta honesta é 503, para todos, e não um 202 silencioso.
2. Ela deixa o segundo fator como está. A recuperação prova só que alguém lê a caixa de entrada, e não faz login, então o próximo login pede o segundo fator como sempre. Se a recuperação o desligasse, a caixa de entrada sozinha abriria a conta. Quem perdeu o celular precisa de outro caminho, com códigos de recuperação ou a secretaria, e um aviso por outro canal.

---

[Guia](../../../docs/localized/README.pt-BR.md) · [Voltar para o projeto](../README.pt-BR.md)

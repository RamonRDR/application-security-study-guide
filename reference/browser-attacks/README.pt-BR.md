# Ataques pelo navegador

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

O que outra página ou um script inserido consegue fazer com o navegador de uma pessoa, e a defesa para cada caso.

## Same-Origin Policy

A regra do navegador que impede uma página de ler as respostas de outra origem. A origem é o esquema, o host e a porta.

**Forma**

```text
origin = scheme + host + port
```

**Exemplo**

```text
http://127.0.0.1:8000    the portal
http://127.0.0.1:9000    another origin, same site
http://localhost:8000    another origin, another site
```

**Cuidado:** Ela impede a leitura, e em geral não o envio. Um formulário de outro site ainda chega ao seu servidor.

**Aprenda:** [No que o navegador confia](../../modules/m05/what-the-browser-trusts/README.pt-BR.md) · [Documentação](https://developer.mozilla.org/en-US/docs/Web/Security/Same-origin_policy)

## Stored XSS

Um texto salvo por um visitante executa como script no navegador de quem abre a página, com a sessão dessa pessoa.

**Forma**

```text
a visitor saves a text, the page writes it as HTML, the browser of another person runs it
```

**Exemplo**

```python
@pytest.mark.parametrize("text", ["<script>practice()</script>", '<img src="x" onerror="practice()">', "<b>bold</b>"])
def test_a_comment_is_text(log_in: LogIn, text: str) -> None:
    ana = log_in("ana")
    page = ana.post("/orders/1/comments", data={"text": text}).text
    assert text not in page and "&lt;" in page
```

**Cuidado:** Tirar a palavra `script` do texto não corrige, porque uma imagem também consegue executar código. Escape o texto quando a página é escrita.

**Aprenda:** [Scripts em um comentário](../../modules/m05/scripts-in-a-comment/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)

## Jinja2 Autoescape

Escreve cada valor de um template em uma forma que o navegador mostra e não obedece. O FastAPI o liga para arquivos com o final `.html`.

**Forma**

```html
<p>{{ value }}</p>
<input value="{{ value }}">
```

**Exemplo**

```html
<ul>{% for comment in comments %}<li>{{ comment.author }}: {{ comment.text }}</li>{% endfor %}</ul>
```

**Cuidado:** O filtro `safe` o desliga para aquele valor. Sempre escreva aspas em volta de um atributo, e para um endereço em `href` aceite só `http` e `https`.

**Aprenda:** [Scripts em um comentário](../../modules/m05/scripts-in-a-comment/README.pt-BR.md) · [Documentação](https://jinja.palletsprojects.com/en/stable/templates/)

## CSRF

Outro site envia um formulário ao seu, e o navegador inclui o cookie da pessoa. O servidor vê uma sessão válida e uma requisição que ninguém quis.

**Forma**

```text
a cookie proves who sent it, and not that the person wanted to
```

**Exemplo**

```python
def test_a_form_without_the_token_changes_nothing(portal: FastAPI, log_in: LogIn) -> None:
    ana, bruno = log_in("ana"), log_in("bruno")
    another = token_of(bruno.cookies["stockgate_session"])
    for token in ("", "x", another, "ñ"):
        assert ana.post("/profile", data={**NEW, "form_token": token}).status_code == 403
    assert "555-0666" not in ana.get("/profile").text
```

**Cuidado:** Uma mudança feita com GET escapa da maioria das defesas, porque um link ou uma imagem basta. Um XSS na sua página vence todas.

**Aprenda:** [Formulários de outro site](../../modules/m05/forms-from-another-site/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)

## CSRF Token

Um texto escondido em cada formulário que só as suas páginas conhecem. Um formulário de outro site não consegue tê-lo.

**Forma**

```html
<input type="hidden" name="form_token" value="{{ form_token }}">
```

**Exemplo**

```python
def token_of(session: str) -> str:
    """A text that only the portal and its own pages know. It changes with the session, and it does not reveal it."""
    return hmac.new(session.encode(), b"form", hashlib.sha256).hexdigest()
```

**Cuidado:** Confira em um só lugar para a aplicação inteira, ou o próximo formulário é esquecido. O token precisa ser da sessão: o de outra pessoa está errado.

**Aprenda:** [Formulários de outro site](../../modules/m05/forms-from-another-site/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)

## Sec-Fetch-Site and Origin Check

Lê dois cabeçalhos que o navegador escreve e uma página não consegue mudar, e recusa um formulário que veio de outro site.

**Forma**

```http
Sec-Fetch-Site: same-origin | same-site | cross-site | none
Origin: https://portal.example
```

**Exemplo**

```python
def came_from_another_site(request: Request) -> bool:
    """Browsers write these two headers, and a page cannot change them. Other programs may not send them."""
    if request.headers.get("sec-fetch-site", "same-origin") not in ("same-origin", "none"):
        return True
    origin = request.headers.get("origin")
    return origin is not None and urlsplit(origin).netloc != request.headers.get("host")
```

**Cuidado:** Navegadores antigos e outros programas podem não enviá-los, então um cabeçalho ausente não prova nada. Mantenha também o token. Compare o host inteiro, e nunca o começo ou o fim dele.

**Aprenda:** [Formulários de outro site](../../modules/m05/forms-from-another-site/README.pt-BR.md) · [Documentação](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Sec-Fetch-Site)

## CORS Origin Allowlist

Deixa uma origem conhecida ler respostas privadas. Ela abre uma parte do que o navegador fecha, então um serviço de que nenhuma outra origem precisa não tem nenhuma.

**Forma**

```http
Access-Control-Allow-Origin: https://app.example
Access-Control-Allow-Credentials: true
Vary: Origin
```

**Exemplo**

```python
ALLOWED = {PARTNER}


def rule_e(origin):
    headers = {"Vary": "Origin"}
    if origin in ALLOWED:
        headers.update(allow(origin))
    return headers
```

**Cuidado:** Repetir qualquer origem, aceitar `null` ou comparar só o fim do nome abre os dados a estranhos. O CORS não barra programas que não são navegadores.

**Aprenda:** [CORS sem brechas](../../modules/m05/cors-without-holes/README.pt-BR.md) · [Documentação](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS)

## Clickjacking

Outro site mostra a sua página, invisível, dentro da dele. A pessoa aperta um botão que vê, e o clique cai em um dos seus.

**Forma**

```html
<iframe src="https://portal.example/orders/2" style="opacity: 0"></iframe>
```

**Exemplo**

```http
Content-Security-Policy: default-src 'none'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'
X-Frame-Options: DENY
```

**Cuidado:** O token do formulário não ajuda, porque o formulário é verdadeiro e tem o token certo. Só ajuda a recusa de ficar dentro de outra página.

**Aprenda:** [Páginas dentro de páginas](../../modules/m05/pages-inside-pages/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Clickjacking_Defense_Cheat_Sheet.html)

---

[Guia](../../docs/localized/README.pt-BR.md) · [Referência](../README.pt-BR.md) · [Anterior: Padrões de controle de acesso](../access-control-patterns/README.pt-BR.md) · [Próxima: Cabeçalhos de segurança](../security-headers/README.pt-BR.md)

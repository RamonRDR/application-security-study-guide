# Formulários de outro site

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Provar um CSRF e recusar formulários que não vieram do portal

## Pré-requisitos

[Política de conteúdo (CSP)](../content-security-policy/README.pt-BR.md) e a pasta `other-site`.

## Conceitos

A primeira aula terminou com um aviso: outra página pode agir sem ver. Um formulário é o jeito mais simples. Qualquer página da internet pode ter um formulário que envia ao Stockgate, e o navegador da Ana inclui o cookie dela. O portal recebe uma requisição correta, de uma pessoa com sessão válida, que essa pessoa nunca quis fazer. Isso é CSRF, cross-site request forgery.

No M03 você escolheu `SameSite=Lax`, e ele barra esse formulário quando vem de outro **site**. Não barra outra porta nem outro subdomínio, que são o mesmo site. Também não faz nada quando um simples link muda dados, porque `Lax` deixa os links passarem. Então o portal precisa da própria prova de que um formulário veio de uma página dele:

- **O que o navegador diz.** Em um formulário, ele escreve `Origin`, e os navegadores modernos também escrevem `Sec-Fetch-Site`. A página não consegue mudar esses cabeçalhos. Se eles indicam outra origem, recuse.
- **O que só as nossas páginas sabem.** Cada formulário tem um campo escondido com um token, feito a partir da sessão. Outra página consegue enviar um formulário, mas não consegue ler o nosso, então não conhece o token.

A segunda ainda funciona quando um navegador antigo não envia nenhum cabeçalho. A [folha de consulta do OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html) compara as opções.

Tudo isso protege as requisições que mudam algo. Então uma regra vem antes: **GET nunca muda dados.**

## Exemplos

Crie `offer.html` em `other-site`. A Ana vê um botão e nada sobre o Stockgate:

```html
<!doctype html>
<h1>Cheap boxes</h1>
<form method="post" action="http://127.0.0.1:8000/profile">
  <input type="hidden" name="phone" value="555-0666">
  <input type="hidden" name="greeting" value="Hello">
  <button>Show the price list</button>
</form>
```

Inicie o portal e o outro site, faça login como Ana, abra `http://127.0.0.1:9000/offer.html` e aperte o botão. Depois escreva a prova em `tests/test_security.py`:

```python
def test_a_form_of_another_site_changes_nothing(log_in):
    ana = log_in("ana")
    form = {"phone": "555-0666", "greeting": "Hello"}
    assert ana.post("/profile", data=form, headers={"Origin": "http://127.0.0.1:9000"}).status_code == 403
    assert ana.post("/profile", data={**form, "form_token": "x"}).status_code == 403
    assert "555-0666" not in ana.get("/profile").text
```

A conferência precisa saber a regra de cada endereço. Em `app/policy.py`, acrescente esta função acima de `check_access`, e use `rule = rule_of(request)` como primeira linha de `check_access`:

```python
def rule_of(request: Request) -> str | set[str] | None:
    return RULES.get(f"{request.method} {request.scope['route'].path}")
```

Crie `app/forms.py`:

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

A transportadora que chama `/webhooks/deliveries` não é um navegador e não tem cookie para ser abusado, então fica fora da conferência. Em `app/main.py`, importe `check_form`, entregue-a à aplicação inteira, depois de `check_access`, e apague a marca `form-sent-by-another-site`:

```python
from app.forms import check_form


    app = FastAPI(title="Stockgate", version=__version__, openapi_url=None,
                  dependencies=[Depends(check_access), Depends(check_form)])
```

Agora as páginas. Em `app/pages.py`, entregue o token a todos os templates:

```python
from app.forms import token_for_pages

pages = Jinja2Templates(directory=Path(__file__).parent / "templates", context_processors=[token_for_pages])
```

Em `app/templates/profile.html`, escreva esta linha logo depois da tag do formulário:

```html
  <input type="hidden" name="form_token" value="{{ form_token }}">
```

Os outros formulários recebem a mesma linha. Copie os templates prontos:

```bash
cp ../application-security-study-guide/stockgate/0.5/app/templates/*.html app/templates/
```

Rode os testes agora. Muitos antigos falham, porque enviam formulários que nenhuma página criou. Eles precisam se comportar como um navegador. Em `tests/conftest.py`, acrescente estes imports e esta classe, e use `Browser(` no lugar de `TestClient(` dentro de `log_in`:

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

Antes da correção, o teste falha com `assert 200 == 403`, e a Ana cai no próprio perfil com um telefone que não escolheu. Apertamos o botão no Chromium 159, no Linux:

| Endereço da oferta | Antes | Depois |
|---|---|---|
| `http://127.0.0.1:9000`, mesmo site | O telefone vira `555-0666` | 403, `This form came from another site` |
| `http://localhost:9000`, outro site | 401, `Log in first` | 401, `Log in first` |

A última linha é o `SameSite=Lax` fazendo a parte dele. Todos os testes passam de novo depois da mudança em `conftest.py`, e o verificador aceita `form-sent-by-another-site`, com os 13 usos normais.

## Erros comuns

Um campo escondido que ninguém confere: é decoração. Recusar uma requisição porque falta `Origin` em um endereço para outros sistemas: programas não o enviam. Colocar o token no endereço de um link: ele fica no histórico e nos logs. Aceitar só o token do último carregamento de página: duas abas abertas param de funcionar. "Open the page again" logo depois de um login em outra aba: a sessão mudou, então a página antiga tem um token antigo. Isso está correto.

## Segurança

A oferta muda um telefone inventado, na sua cópia, e isso basta. Um formulário assim, em uma página que uma pessoa real abre, age em nome dessa pessoa. Apague a pasta `data` quando terminar, para ter o telefone antigo de volta.

## Atividade guiada

1. Três colegas propõem outras correções. Para cada uma, diga se o ataque ainda funciona e por quê: (a) aceitar o formulário quando `Origin` começa com `http://127.0.0.1`; (b) acrescentar ao formulário um campo escondido com o valor `1f0c` e exigir exatamente esse valor; (c) só mudar o cookie para `SameSite=Strict`.
2. A Nortefrio quer um link em um e-mail, `GET /orders/2/approve`, "para a Carla aprovar com um clique". O que as defesas desta aula fazem com ele? Proponha outro fluxo com um clique a mais.
3. O Bruno também tem uma conta, então consegue ler um token de verdade na própria página. Escreva um teste que coloca o token do Bruno em um formulário enviado com a sessão da Ana. O que o portal responde, e qual linha decide isso?

Compare com a [resposta](../answers/README.pt-BR.md#formulários-de-outro-site).

## Resumo

Um cookie válido prova quem é, e não que a pessoa quis. Recuse um formulário quando o navegador indica outra origem, exija um token da sessão e confira os dois em um só lugar, para a aplicação inteira. Mantenha `SameSite` como mais uma camada, e nunca mude dados com GET.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Política de conteúdo (CSP)](../content-security-policy/README.pt-BR.md) · [Próxima: CORS sem brechas](../cors-without-holes/README.pt-BR.md)

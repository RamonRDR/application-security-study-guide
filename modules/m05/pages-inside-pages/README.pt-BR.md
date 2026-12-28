# Páginas dentro de páginas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Impedir que outro site mostre o portal dentro da própria página

## Pré-requisitos

[CORS sem brechas](../cors-without-holes/README.pt-BR.md), o arquivo `app/headers.py` e a pasta `other-site`.

## Conceitos

Uma página pode mostrar outra dentro dela, em um `iframe`. A página de fora não consegue ler a de dentro, porque as origens são diferentes. Mas ela escolhe o tamanho, a posição e a transparência do frame. Pode deixar o portal invisível e pôr o próprio desenho no mesmo lugar. A Carla acha que aperta "Mostrar os preços", e o clique cai em "Approve 3500 cents". Isso é clickjacking.

Veja o que as últimas defesas fazem aqui. O formulário é verdadeiro, está em uma página verdadeira do portal e tem o token certo. `Origin` é o portal. Tudo é verdade, menos o que a Carla vê. **A página precisa se recusar a ficar dentro de outra.** Dois cabeçalhos dizem isso:

| | `frame-ancestors` na política | `X-Frame-Options` |
|---|---|---|
| Ninguém | `'none'` | `DENY` |
| Só a mesma origem | `'self'` | `SAMEORIGIN` |
| Um parceiro | A origem dele, como `https://intranet.nortefrio.example` | Impossível. [`ALLOW-FROM` é obsoleto](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Frame-Options), e os navegadores o ignoram |

Quando os dois existem, o [padrão do HTML](https://html.spec.whatwg.org/multipage/speculative-loading.html#the-x-frame-options-header) manda o navegador ignorar o antigo. Mantenha-o só para navegadores antigos, e com o mesmo sentido. Um detalhe: [`default-src 'none'` não cobre os frames](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/frame-ancestors) em volta da página. A sua política rígida ainda os permite.

## Exemplos

Crie `frame.html` em `other-site`. Aqui o frame é visível. Só precisamos provar que o portal o aceita:

```html
<!doctype html>
<h1>Cheap boxes</h1>
<p>Press the button to see our prices.</p>
<iframe src="http://127.0.0.1:8000/orders/2" width="700" height="500"></iframe>
```

Inicie o portal e o outro site. Faça login como `carla`, abra `http://127.0.0.1:9000/frame.html` e aperte "Approve 3500 cents" dentro do frame. Depois escreva o teste, em `tests/test_security.py`:

```python
def test_no_other_page_shows_the_portal(log_in):
    headers = log_in("ana").get("/orders/2").headers
    assert "frame-ancestors 'none'" in headers.get("content-security-policy", "")
    assert headers.get("x-frame-options") == "DENY"
```

Mude `HEADERS`, em `app/headers.py`, e apague a marca `page-inside-another-page` de `app/main.py`:

```python
HEADERS = {
    # The pages have no script, style, image or connection. A script that enters by mistake does not run.
    "Content-Security-Policy": "default-src 'none'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'",
    # The same as frame-ancestors, for old browsers.
    "X-Frame-Options": "DENY",
}
```

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py page-inside-another-page
```

## Resultados esperados

Antes da correção, o clique dentro da página do outro site aprova o pedido. Dá para ver no portal:

```text
Serra Azul: Packing tape, 3500 cents, approved
```

Depois dela, o frame não tem o portal, e o console do Chromium 159, no Linux, explica:

```text
Framing 'http://127.0.0.1:8000/' violates the following Content Security Policy directive:
"frame-ancestors 'none'". The request has been blocked.
```

Os testes passam, e o verificador não acha problema. A partir de `localhost:9000`, o frame só mostrava `Log in first` mesmo antes da correção, porque `SameSite=Lax` não envia o cookie a um frame de outro site.

## Erros comuns

Escrever `frame-ancestors` em uma tag `meta` da página: os navegadores a ignoram ali. Proteger só a página da lista: o botão está na página do pedido. Confundir com `frame-src`, que diz o que as nossas páginas podem mostrar dentro delas. Um script que confere se a página está sozinha: a página de fora consegue desligar os scripts do frame, e a nossa política não tem scripts de qualquer forma.

## Segurança

O frame visível é a prova inteira. Não é preciso escondê-lo nem alinhar um botão falso. Em um relatório sobre um sistema que você pode testar, "esta página aceita ficar dentro de outra, e tem este botão" basta. Apague a pasta `data` para abrir o pedido 2 de novo.

## Atividade guiada

1. Para cada resposta de um servidor, diga se um navegador moderno deixa `https://other-site.example` mostrar a página: (a) `Content-Security-Policy: default-src 'none'`; (b) `X-Frame-Options: ALLOW-FROM https://intranet.nortefrio.example`; (c) `X-Frame-Options: DENY` junto com `Content-Security-Policy: frame-ancestors https://other-site.example`; (d) `Content-Security-Policy: frame-ancestors 'self'`.
2. A intranet da Nortefrio, em `https://intranet.nortefrio.example`, quer mostrar os pedidos que esperam aprovação dentro da primeira página dela. O portal está em `https://stockgate.nortefrio.example`. Projete isso: qual página pode ficar em um frame, qual cabeçalho ela envia, o que pode conter e o que deve ficar fora dela.
3. Explique a um colega, em duas frases, por que o token dos formulários não impede o clickjacking.

Compare com a [resposta](../answers/README.pt-BR.md#páginas-dentro-de-páginas).

## Resumo

Um frame deixa outra página escolher o que a pessoa vê em volta dos seus botões. Recuse frames em toda resposta com `frame-ancestors 'none'`, e repita com `X-Frame-Options` para navegadores antigos. Se uma página realmente precisa ficar dentro de outra, abra só essa página, só para essa origem, e deixe os botões perigosos de fora.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: CORS sem brechas](../cors-without-holes/README.pt-BR.md) · [Próxima: Cabeçalhos com motivo](../headers-with-a-reason/README.pt-BR.md)

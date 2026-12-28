# Cabeçalhos com motivo

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Escolher os cabeçalhos de segurança de um serviço e testar que toda resposta os tem

## Pré-requisitos

[Páginas dentro de páginas](../pages-inside-pages/README.pt-BR.md) e o arquivo `app/headers.py`.

## Conceitos

Listas de cabeçalhos de segurança são fáceis de achar e de colar, e há sites que dão uma nota por eles. Um cabeçalho colado que ninguém entende causa dois problemas: quebra algo mais tarde, e alguém remove todos. Dê a cada cabeçalho um motivo e conheça o custo dele:

| Cabeçalho | Motivo no Stockgate | Custo |
|---|---|---|
| `Content-Security-Policy` | Um script inserido não roda, e nenhuma outra página mostra o portal | Cada novo tipo de conteúdo pede uma mudança |
| `X-Frame-Options: DENY` | A mesma recusa de frames, para navegadores antigos | Mais uma linha para manter igual à política |
| `X-Content-Type-Options: nosniff` | O navegador não adivinha que um texto é na verdade um script ou uma página | Um script ou estilo com o tipo errado para de funcionar |
| `Referrer-Policy: same-origin` | Um site aberto a partir de um pedido não fica sabendo o endereço desse pedido | Os parceiros não veem que uma visita veio do portal |
| `Cross-Origin-Resource-Policy: same-origin` | Outra origem não carrega um documento do portal como imagem ou script | Ninguém consegue usar as nossas imagens em outro site |
| `Cross-Origin-Opener-Policy: same-origin` | Uma página que abriu o portal em uma janela nova não mantém controle sobre essa janela | Um login ou pagamento em uma janela de outro site pode parar de funcionar |
| `Cache-Control: no-store` | Em um computador compartilhado, o botão "voltar" não mostra um pedido depois do logout | O navegador pede tudo de novo |

Um cabeçalho é diferente: `Strict-Transport-Security`, ou HSTS. Ele diz "por este número de segundos, use só HTTPS comigo". Fecha as visitas sem criptografia. Mas o navegador **se lembra** dele. Se o seu certificado quebrar amanhã, a pessoa não tem um botão para continuar, e você não consegue retirar a ordem [sem um HTTPS que funcione](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Strict-Transport-Security). Envie-o só quando o HTTPS estiver pronto para ficar, e comece com um tempo curto.

## Exemplos

Um cabeçalho só protege as respostas que o têm, e as pessoas testam só a página que deu certo. Este teste pede seis tipos de resposta. Coloque-o em `tests/test_security.py` e acrescente aos imports do topo o que faltar: `policy`, de `app`, e `HEADERS`, de `app.headers`.

```python
def test_every_kind_of_answer_has_every_header(portal, visitor, log_in, monkeypatch):
    @portal.get("/broken")
    def broken():
        raise RuntimeError("practice")

    monkeypatch.setitem(policy.RULES, "GET /broken", policy.ANYONE)
    stranger = TestClient(portal, base_url="http://127.0.0.1", client=("192.0.2.10", 50000))
    ana = log_in("ana")
    answers = [ana.get("/orders"), ana.get("/", follow_redirects=False), visitor.get("/orders"),
               stranger.get("/orders"), visitor.get("/nothing"), visitor.get("/broken")]
    assert [answer.status_code for answer in answers] == [200, 303, 401, 403, 404, 500]
    assert "Cache-Control" in HEADERS
    for answer in answers:
        assert {name: answer.headers.get(name) for name in HEADERS} == HEADERS


def test_https_is_remembered_only_when_it_exists(visitor, monkeypatch):
    assert "strict-transport-security" not in visitor.get("/login").headers
    monkeypatch.setenv("STOCKGATE_HTTPS", "1")
    assert visitor.get("/login").headers.get("strict-transport-security") == "max-age=31536000"
```

Complete `app/headers.py`:

```python
"""What the browser may do with an answer of the portal. Each header has a reason, and every answer has them all."""
import os

HEADERS = {
    # The pages have no script, style, image or connection. A script that enters by mistake does not run.
    "Content-Security-Policy": "default-src 'none'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'",
    # The same as frame-ancestors, for old browsers.
    "X-Frame-Options": "DENY",
    # A document is what its type says, even if its content looks like a page.
    "X-Content-Type-Options": "nosniff",
    # Another site does not learn which order was open.
    "Referrer-Policy": "same-origin",
    # Another site does not load a document as an image, or keep a hold on this window.
    "Cross-Origin-Resource-Policy": "same-origin",
    "Cross-Origin-Opener-Policy": "same-origin",
    # After the logout, the button "back" does not show an order.
    "Cache-Control": "no-store",
}


def headers() -> dict[str, str]:
    if os.environ.get("STOCKGATE_HTTPS") == "1":
        return {**HEADERS, "Strict-Transport-Security": "max-age=31536000"}
    return HEADERS
```

Em `app/main.py`, mude o import para `from app.headers import headers`, e no middleware use `response.headers.update(headers())`. Depois confira o módulo inteiro:

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py M05
```

## Resultados esperados

Antes da mudança, os dois testes falham. Depois dela, todos passam, e o verificador mostra:

```text
3 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

Teste um motivo à mão: abra um pedido, faça logout e aperte o botão "voltar". No Chromium 159, no Linux, o pedido aparecia de novo sem `no-store`. Com ele, o navegador perguntou ao portal, e a página mostrou `Log in first`.

Três cabeçalhos conhecidos ficaram de fora de propósito. `X-XSS-Protection` está obsoleto e [podia criar falhas](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-XSS-Protection) em navegadores antigos. `Permissions-Policy` limita a câmera, a localização e outros, e estas páginas não executam nenhum script que pudesse pedi-los. `Cross-Origin-Embedder-Policy` serve a páginas que precisam de funções especiais do navegador.

## Erros comuns

Escolher `Referrer-Policy: no-referrer` "porque é mais rígido": o navegador então envia `Origin: null` nos nossos próprios formulários, e o portal recusa o próprio login com 403. Nós testamos. Definir os cabeçalhos em cada função: a próxima função esquece. Defini-los só no proxy: os testes da aplicação não os veem, e outro caminho até o serviço fica sem nenhum. Enviar HSTS por `http`: o navegador o ignora.

## Segurança

Não ligue `STOCKGATE_HTTPS` para "testar" HSTS com um domínio real, e nunca acrescente `includeSubDomains` em uma empresa sem ter a lista dos subdomínios dela. Um site que dá notas a cabeçalhos envia requisições ao endereço que você digita: use só com sistemas seus.

## Atividade guiada

1. Em `app/main.py`, mova a função `every_answer_has_headers`, com o decorador dela, para cima de `only_this_machine`. Quais das seis respostas perdem os cabeçalhos? Preveja, rode o teste e devolva a função ao lugar.
2. Outro serviço da Nortefrio entrega as fotos públicas dos produtos, que os fornecedores mostram nos próprios sites. Alguém copiou para ele os sete cabeçalhos do Stockgate. Quais quebram ou prejudicam esse serviço, e o que você enviaria?
3. O site `https://nortefrio.example` quer HSTS por um ano com `includeSubDomains`. Uma página antiga da impressora só responde em `http://printer.nortefrio.example`. O que acontece com os funcionários, e que plano você propõe?
4. Compare o seu portal com a etapa pronta: copie o teste dela e olhe as diferenças.

```bash
cp ../application-security-study-guide/stockgate/0.5/tests/test_browser.py tests/
python -m pytest -q
git diff --no-index --stat app ../application-security-study-guide/stockgate/0.5/app
```

Compare com a [resposta](../answers/README.pt-BR.md#cabeçalhos-com-motivo).

## Resumo

Escolha cada cabeçalho por um motivo, escreva o motivo ao lado e teste todo tipo de resposta, também as recusas e os erros. Trate o HSTS como uma promessa que você não consegue desfazer depressa. Um cabeçalho nunca conserta o código: ele limita o dano quando o código falha.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Páginas dentro de páginas](../pages-inside-pages/README.pt-BR.md)

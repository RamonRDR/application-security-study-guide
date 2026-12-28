# Política de conteúdo (CSP)

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Escrever uma política que barra um script mesmo quando o escape falha

## Pré-requisitos

[Scripts em um comentário](../scripts-in-a-comment/README.pt-BR.md), com os comentários já escapados, e a pasta `other-site`.

## Conceitos

O escape funciona em todas as linhas de todos os templates, até alguém escrever `safe` com pressa. Uma segunda defesa não deveria depender dessa linha. O portal sabe algo que o navegador não sabe: as páginas dele não têm nenhum script. Se o portal disser isso em um cabeçalho, o navegador pode recusar qualquer script que apareça.

Esse cabeçalho é `Content-Security-Policy`. Cada parte, chamada de diretiva, responde a uma pergunta:

| Diretiva | O que ela diz |
|---|---|
| `default-src 'none'` | Não carregue nem execute nada: nenhum script, estilo, imagem, fonte ou conexão. É a resposta para cada tipo que não tem uma diretiva própria |
| `form-action 'self'` | Os formulários vão só para o portal. `default-src` não cobre isso |
| `base-uri 'none'` | Nenhuma tag muda o começo dos endereços relativos. `default-src` também não cobre isso |

Comece com "nada" e abra o que as páginas precisam. Uma página que precisa de um script próprio tem duas opções honestas: um arquivo, permitido por `script-src 'self'`, ou um **nonce**. Um nonce é um valor aleatório, novo em cada resposta, escrito na política e no script bom. Um script que um visitante inseriu não o conhece. `'unsafe-inline'` permite todo script dentro da página, e assim abre mão da defesa.

O custo é trabalho. Cada nova imagem ou script de outro lugar pede uma mudança na política, e um sistema antigo quebra no primeiro dia. A [MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP) tem a lista completa, e a atividade mostra como começar sem quebrar nada.

## Exemplos

Primeiro a prova, em `tests/test_security.py`:

```python
def test_every_answer_has_the_policy(visitor, log_in):
    for answer in (visitor.get("/login"), visitor.get("/orders"), log_in("ana").get("/orders/1")):
        assert "default-src 'none'" in answer.headers.get("content-security-policy", "")
```

Crie `app/headers.py`:

```python
"""What the browser may do with an answer of the portal."""

HEADERS = {
    # The pages have no script, style, image or connection. A script that enters by mistake does not run.
    "Content-Security-Policy": "default-src 'none'; form-action 'self'; base-uri 'none'",
}
```

Em `app/main.py`, importe-o e acrescente este middleware em `create_app`, depois da função `only_this_machine`:

```python
from app.headers import HEADERS


    # The last one added is the first one to run, so it also sees the refusals and the errors above.
    @app.middleware("http")
    async def every_answer_has_headers(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        response = await call_next(request)
        response.headers.update(HEADERS)
        return response
```

Os testes passam, mas só provam que o cabeçalho existe. Para provar que ele protege, quebre a primeira defesa **por um momento**: devolva `|safe` depois de `comment.text`, inicie o portal, abra o pedido 1 como Ana e olhe o comentário da última aula. Se você apagou `data`, envie-o de novo. Aperte F12 e leia o console.

## Resultados esperados

O título não muda. O Chromium 159, no Linux, diz o motivo. Encurtamos a mensagem:

```text
Executing inline event handler violates the following Content Security Policy directive 'default-src 'none''.
[...] The action has been blocked.
```

A falha da última aula está aberta neste momento, e não executa. Agora tire o `|safe` de novo e rode os testes. Mantenha as duas defesas: a política é a rede embaixo do escape, e não um substituto.

Você também pode notar que `fetch("/orders")`, digitado no console do portal como no M03, agora falha com uma mensagem sobre `connect-src`. A página não pode se conectar a nada, nem ao próprio portal.

## Erros comuns

Acrescentar `'unsafe-inline'` porque um script parou: os scripts inseridos também voltam. Um nonce fixo, escrito no template: o atacante o copia da página. Permitir um host inteiro de arquivos públicos: qualquer pessoa pode ter lá um arquivo que ajude. Escrever `none` sem as aspas simples: vira o nome de um host. Esquecer de tirar o `|safe` depois da experiência: o teste da última aula pega.

## Segurança

Abra a primeira defesa só na sua cópia, e só durante a experiência. Em uma equipe, uma política rígida demais impede as pessoas de trabalhar, e elas a desligam. Comece observando, como na atividade.

## Atividade guiada

1. Com `|safe` no template, imagine cada um destes comentários, um por vez. A política o impede? (a) `<b>bold</b>`; (b) uma imagem de `http://127.0.0.1:9000`; (c) um formulário falso, "digite a sua senha de novo", que envia para `http://127.0.0.1:9000`; (d) um link com o texto "Continue" para esse mesmo endereço. Teste dois deles e depois tire o `|safe`.
2. Copie a página pequena para uma pasta sua, inicie-a e abra `http://127.0.0.1:9100`. Dois scripts rodam, e só um é seu. Mude a função `answer` em `page.py`, para que só o script da página rode:

```bash
cp -r ../application-security-study-guide/practice/m05/content-security-policy ../policy
cd ../policy
python page.py
```

3. Pare e inicie com `python page.py report`. O nome do cabeçalho vira `Content-Security-Policy-Report-Only`. O que a página faz agora, e o que aparece no terminal? Use isso para escrever um plano, em quatro passos, para uma loja com 200 páginas antigas.

Compare com a [resposta](../answers/README.pt-BR.md#política-de-conteúdo-csp).

## Resumo

A política diz ao navegador o que as páginas realmente usam, e todo o resto é recusado. Comece com `'none'`, abra pouco, use um nonce para um script dentro da página e observe antes de bloquear. Ela barra o script quando o escape falha. Não barra um texto falso nem um link.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Scripts em um comentário](../scripts-in-a-comment/README.pt-BR.md) · [Próxima: Formulários de outro site](../forms-from-another-site/README.pt-BR.md)

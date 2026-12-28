# No que o navegador confia

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Explicar o que é uma origem e o que o navegador envia sem perguntar

## Pré-requisitos

[Revisar o controle de acesso](../../m04/reviewing-access-control/README.pt-BR.md) e a sua pasta `my-stockgate`, com as correções do M04.

## Conceitos

O M04 decide o que cada pessoa pode fazer. Só que o portal nunca vê uma pessoa. Ele vê um navegador, e o navegador da Ana tem outras páginas abertas ao mesmo tempo. Uma delas pode ser hostil. O que ela consegue fazer com o Stockgate?

O navegador separa as páginas por **origem**: o esquema, o host e a porta, juntos. `http://127.0.0.1:8000` e `http://127.0.0.1:9000` são duas origens. Uma página lê à vontade o que é da própria origem. Ela não consegue ler as respostas de outra, a não ser que a outra permita. Essa é a política de mesma origem.

Os cookies usam um grupo maior, o **[site](https://developer.mozilla.org/en-US/docs/Glossary/Site)**: o esquema e o domínio que alguém registrou, como `nortefrio.example`. A porta e o subdomínio não contam. `SameSite` compara sites, e não origens.

| Uma página de outra origem | Consegue? |
|---|---|
| Enviar uma requisição ao portal: um link, um formulário, uma imagem, um script que chama `fetch` | Sim |
| Fazer o navegador incluir nela o cookie da Ana | Depende de `SameSite` e do tipo de requisição |
| Ler a resposta | Não, a não ser que o portal permita |

Leia a primeira e a última linha juntas: **a outra página pode agir sem ver.** Contra o roubo de dados, o navegador ajuda você. Para mudar dados, enviar já basta. E ninguém pergunta à Ana: o navegador inclui o cookie sozinho.

## Exemplos

Você vai ser o outro site. Crie a pasta `other-site`, ao lado de `my-stockgate`. Em `my-stockgate`:

```bash
cp -r ../application-security-study-guide/practice/m05/what-the-browser-trusts ../other-site
python -m app
```

Em um segundo terminal, também em `my-stockgate`, inicie o outro site:

```bash
python -m http.server 9000 --bind 127.0.0.1 --directory ../other-site
```

Essa página tem um link para o portal e um botão. A parte importante do botão é uma requisição, que pede ao navegador para incluir os cookies:

```text
fetch("http://127.0.0.1:8000/orders", {credentials: "include"})
```

Faça login no portal como `ana`, em `http://127.0.0.1:8000`. Depois abra o outro site pelos dois nomes, `http://127.0.0.1:9000` e `http://localhost:9000`. Em cada um, aperte o botão, olhe a última linha do terminal do portal e depois siga o link.

## Resultados esperados

Fizemos isso no Chromium 159, no Linux:

| O outro site | O que a página dele vê | O que o portal respondeu ao botão | O link |
|---|---|---|---|
| `127.0.0.1:9000`: outra origem, mesmo site | `TypeError: Failed to fetch` | 200, com os pedidos da Ana | Abre os pedidos |
| `localhost:9000`: outra origem, outro site | `TypeError: Failed to fetch` | 401, porque o cookie não viajou | Abre os pedidos |

A página vê o mesmo erro duas vezes, e o portal viu duas histórias diferentes. Na primeira, ele reconheceu a Ana, fez o trabalho e enviou os pedidos. Só então o navegador se recusou a mostrá-los à página. Na segunda, `SameSite=Lax` segurou o cookie, mas o deixou ir com o link, porque um link abre o portal na frente da pessoa.

## Erros comuns

Ler "Failed to fetch" como "a requisição não chegou": olhe o servidor antes de dizer isso. Tratar duas portas como dois sites: os cookies [não separam portas](https://datatracker.ietf.org/doc/html/rfc6265#section-8.5), então o outro servidor da sua máquina até recebe o cookie do portal. Confiar em todo subdomínio: um blog esquecido em `blog.nortefrio.example` é o mesmo site que o portal. Abrir o portal como `localhost:8000` neste exercício: esse é outro host, com outro cookie.

## Segurança

Os dois servidores escutam só em `127.0.0.1`. O segundo mostra todos os arquivos da pasta dele, então não guarde mais nada em `other-site` e nunca o inicie na sua pasta pessoal. Pare os dois com Ctrl+C quando terminar.

## Atividade guiada

1. Compare cada endereço com `https://app.nortefrio.example/orders`. É a mesma origem? É o mesmo site? (a) `https://app.nortefrio.example/mail`; (b) `http://app.nortefrio.example/orders`; (c) `https://app.nortefrio.example:8443/`; (d) `https://help.nortefrio.example/`; (e) `https://nortefrio.example.other-site.example/`.
2. Preveja o que o botão e o link fazem, a partir de cada um dos dois nomes, se o cookie tiver `SameSite=Strict`. Depois mude `samesite` em `app/sessions.py`, faça login de novo e confira. Desfaça a mudança.
3. Uma página de outra origem não consegue ler os pedidos. Cite duas coisas que ela ainda poderia causar no portal de hoje, se a Ana ou a Carla a visitar.

Compare com a [resposta](../answers/README.pt-BR.md#no-que-o-navegador-confia).

## Resumo

A origem é esquema, host e porta, e decide quem lê. O site é mais amplo, e decide quando os cookies com `SameSite` viajam. Outra página sempre consegue enviar, e o navegador pode incluir o cookie sem perguntar a ninguém. As próximas aulas fecham, um por um, os caminhos que restam.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Próxima: Scripts em um comentário](../scripts-in-a-comment/README.pt-BR.md)

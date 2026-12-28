# CORS sem brechas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Encontrar as configurações de CORS que abrem dados privados a qualquer site

## Pré-requisitos

[Formulários de outro site](../forms-from-another-site/README.pt-BR.md). Esta aula não ensina como funciona um preflight. Para uma revisão, veja [CORS](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m05/cors/README.pt-BR.md).

## Conceitos

Na primeira aula, o navegador se recusou a mostrar os pedidos a outra origem. CORS é o jeito de um servidor dizer "esta origem pode ler". Muita gente o conhece como uma mensagem vermelha no console e procura a linha que faz a mensagem sumir. Essa linha abre a porta.

Lembre-se de duas coisas. CORS nunca acrescenta proteção: só remove uma parte da que o navegador já dá. E **um serviço de que nenhuma outra origem precisa tem a configuração mais segura: nenhuma.** O Stockgate é assim. As páginas dele vêm da mesma origem, e os dois parceiros são programas, que não obedecem ao CORS.

Quando outra origem precisa ler dados privados com um cookie, a resposta precisa de `Access-Control-Allow-Credentials: true` e da origem exata em `Access-Control-Allow-Origin`. O navegador [recusa o sinal `*`](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS) aqui. Então os serviços calculam a origem a partir da requisição, e cometem quatro erros clássicos:

- **Repetir qualquer origem.** É o `*` que o navegador recusou, escrito à mão.
- **Aceitar `null`.** Parece "ninguém". Uma página aberta de um arquivo, ou dentro de um frame fechado, tem essa origem, e qualquer um consegue criar uma.
- **Comparar o fim do nome.** Qualquer um pode registrar um nome que termina com as mesmas letras.
- **Comparar o começo.** O seu nome pode ser o começo do nome de outra pessoa.

## Exemplos

O portal não tem nada para corrigir, então esta aula tem um pequeno serviço de preços. Em `my-stockgate`:

```bash
cp -r ../application-security-study-guide/practice/m05/cors-without-holes ../cors
cd ../cors
python server.py
```

Abra `http://127.0.0.1:9100` duas vezes. A primeira visita dá a você um cookie, e a segunda mostra um preço privado. Agora inicie o outro site na porta 9000 como antes, abra `http://127.0.0.1:9000`, aperte F12 e peça o preço no console dele:

```text
await (await fetch("http://127.0.0.1:9100/", {credentials: "include"})).text()
```

Depois pare o serviço, inicie-o com a primeira regra de `rules.py` e peça de novo:

```bash
python server.py A
```

## Resultados esperados

Isto é o que a página da outra origem recebeu no Chromium 159, no Linux:

| Serviço | Resultado no console da porta 9000 |
|---|---|
| Sem CORS | `TypeError: Failed to fetch` |
| Regra A | `{"price": 3500}` |

Nos dois casos o terminal do serviço mostra a requisição, e o preço foi enviado. Só o cabeçalho decide quem o lê. A partir de `localhost:9000`, a regra A mostra `Load this page again`: a origem também é permitida ali, mas `SameSite=Lax` deixou o cookie em casa. Muitos serviços precisam de `SameSite=None` para funcionar com outro site, e então nada mais segura a porta.

## Erros comuns

Usar CORS contra CSRF: um formulário é enviado sem perguntar nada ao CORS. Testar com `curl` e concluir que o serviço está aberto: só os navegadores aplicam essa regra. Achar que `*` está sempre errado: para dados públicos sem cookies, é a resposta certa. É errado para um serviço dentro da empresa sem login, porque o navegador de um funcionário consegue alcançá-lo. Esquecer `Vary: Origin` quando a resposta depende da origem: um cache dá a uma origem a resposta de outra.

## Segurança

O serviço tem um preço inventado e escuta em `127.0.0.1`. Os nomes que terminam em `.example` são reservados para textos como este e não pertencem a ninguém. Não envie origens inventadas a um serviço real para ver o que ele responde, a não ser que você tenha permissão para testá-lo.

## Atividade guiada

1. Só `https://app.nortefrio.example` deveria ler os preços. Leia as regras A a D em `rules.py`. Para cada uma, escreva uma origem de um atacante que ela aceita, ou diga que não há nenhuma. Depois rode `python try_origins.py`, em que `R` quer dizer que a página pode ler.
2. Escreva `rule_e` e rode o programa de novo. Só a primeira linha da coluna E pode ter um `R`.
3. Revise estas duas configurações de um serviço FastAPI que usa cookies. Quais origens podem ler as respostas privadas dele? Escreva uma melhor.

```python
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True)
app.add_middleware(CORSMiddleware, allow_origin_regex=r"https://.*nortefrio.example", allow_credentials=True)
```

Compare com a [resposta](../answers/README.pt-BR.md#cors-sem-brechas).

## Resumo

CORS abre, nunca fecha. Se nenhuma outra origem precisa do seu serviço, não envie nada. Se uma precisa, compare a origem inteira com uma lista curta, nunca `null`, e dê credenciais só a essa lista. E lembre que a requisição chega de qualquer jeito.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Formulários de outro site](../forms-from-another-site/README.pt-BR.md) · [Próxima: Páginas dentro de páginas](../pages-inside-pages/README.pt-BR.md)

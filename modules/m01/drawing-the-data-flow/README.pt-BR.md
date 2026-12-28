# Desenhar o fluxo de dados

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Desenhar as pessoas, os processos, os armazenamentos e as conexões de um sistema

## Pré-requisitos

[Quem atacaria](../who-would-attack/README.pt-BR.md) e o jeito de ler código de [Seguir uma requisição](../../m00/following-a-request/README.pt-BR.md).

## Conceitos

No M00 você seguiu uma requisição. Agora você precisa de todas em uma página, porque a entrada de que ninguém se lembra é a entrada que ninguém protege. O desenho se chama diagrama de fluxo de dados e só tem quatro tipos de coisa:

| Coisa | O que é | No Stockgate |
|---|---|---|
| Externo | Uma pessoa ou um sistema que você não controla | O navegador de um fornecedor |
| Processo | Código seu que executa | O portal |
| Armazenamento | Onde os dados esperam | O arquivo `stockgate.db` |
| Fluxo | Dados que vão de um para outro | O comentário que a Ana envia |

Desenhe cada fluxo como uma seta que começa em quem inicia a conversa, escreva nela o que viaja e dê um número. A resposta volta pela mesma seta. Os números permitem dizer "a ameaça no F2" no resto do módulo.

Não desenhe funções nem tabelas. Um desenho com tudo é uma segunda cópia do código, e ninguém mantém duas cópias iguais. Se não cabe em uma página, tem coisa demais.

## Exemplos

O Mermaid faz um diagrama a partir de texto, e o [GitHub mostra](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams) o desenho dentro de um arquivo Markdown, em um bloco de código com o nome `mermaid`. O texto continua legível em qualquer editor. Este é o caminho de um comentário:

```mermaid
flowchart LR
    supplier([Browser of a supplier])
    portal[Portal]
    base[(stockgate.db)]
    supplier -->|F2 cookie and comment| portal
    portal <-->|F7 comments| base
```

Para achar as outras entradas, não confie no menu. Pergunte ao programa. Crie o arquivo `list_routes.py` em `my-stockgate`:

```python
from app.main import create_app

for path, methods in create_app().openapi()["paths"].items():
    print(*(method.upper() for method in methods), path)
```

```bash
python list_routes.py
```

## Resultados esperados

Cada linha tem os métodos e o endereço de uma entrada:

```text
GET /health
GET POST /login
POST /logout
GET POST /forgot
GET POST /reset
GET /mail
GET POST /profile
GET /staff/people
GET /orders
GET /orders/{order_id}
POST /orders/{order_id}/comments
POST /orders/{order_id}/price
POST /orders/{order_id}/documents
GET /orders/{order_id}/document
GET /feed/orders
POST /webhooks/deliveries
POST /orders/{order_id}/tracking
```

Nenhuma página tem um link para `/feed/orders` nem para `/webhooks/deliveries`. Um desenho feito a partir das telas esqueceria as duas, e elas são as entradas usadas por sistemas, não por pessoas.

A lista tem limites. Ela mostra só as entradas que o FastAPI documenta: falta a primeira página, `/`, porque o código pediu para deixá-la de fora. E nenhuma lista de entradas mostra o que **sai** do portal. Para isso, procure no código o que abre um arquivo, um banco ou um endereço.

## Erros comuns

Desenhar de memória: desenhe a partir do programa e depois pergunte a um colega o que falta. Uma seta chamada "dados": escreva quais dados. Juntar fornecedor e funcionários em uma caixa chamada "usuário": eles podem fazer coisas diferentes, então são dois. Deixar de fora "só uma integração pequena": ela é uma entrada como as outras.

## Segurança

Escreva que tipo de dado viaja, e nunca um valor: "chave", e não a chave. Não cole o desenho de um sistema real em um site público que faz diagramas, porque o texto pode ir para o servidor de outra pessoa.

## Atividade guiada

1. Acrescente a seção `## Data flow` e desenhe o portal inteiro. Todo endereço da lista precisa pertencer a um dos seus fluxos. Separe a pessoa sem login, o fornecedor e os funcionários.
2. O portal tem dois armazenamentos. Ache os dois e diga em que função cada um é lido.
3. Um fluxo começa no portal e vai para um externo. Qual é, e quem escolhe para onde ele vai?

Você pode desenhar no papel e usar uma tabela de fluxos no arquivo. Compare com a [resposta](../answers/README.pt-BR.md#desenhar-o-fluxo-de-dados).

## Resumo

Quatro tipos de coisa bastam: externos, processos, armazenamentos e fluxos numerados. Tire as entradas do programa, não das telas, e procure no código o que sai. Uma página, com nomes que todos entendem.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Quem atacaria](../who-would-attack/README.pt-BR.md) · [Próxima: Fronteiras de confiança](../trust-boundaries/README.pt-BR.md)

# Busca sem injeção

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Provar e corrigir a injeção de SQL na busca de um catálogo pequeno.

**Nível:** Junior · **Tempo:** 3-4 horas · **Antes:** [Injeção de SQL no portal](../../modules/m02/sql-injection-in-the-portal/README.pt-BR.md)

## Contexto

Um viveiro de plantas tem um catálogo público. O visitante busca por uma parte do nome, escolhe uma categoria e ordena a lista. O serviço também conta os resultados para o botão da página. Duas pessoas o escreveram, em momentos diferentes, e cada uma montou o SQL de um jeito.

Ontem uma cliente buscou por `lion's` e viu um erro. O dono pede que você corrija "o problema do apóstrofo". Você desconfia que ele é maior: o mesmo banco tem plantas que ninguém anunciou ainda e os telefones dos produtores.

Primeiro prove a falha com testes seus. Depois corrija, em todo lugar que recebe um texto do visitante.

## Requisitos

1. `GET /plants` recebe `term`, `category`, `sort` e `direction`, todos opcionais. `GET /plants/count` recebe `term` e `category`. Os nomes e o formato das respostas não mudam.
2. Nenhum texto do visitante muda a consulta. Um texto que não está em nenhum nome, tenha o que tiver, não encontra nada e recebe 200.
3. `%`, `_` e `\` no termo são caracteres comuns: `100%` encontra só um nome com `100%`.
4. `sort` é `name`, `price` ou `newest`, e `direction` é `asc` ou `desc`. Sem eles, a lista é por `name` e `asc`. Qualquer outro valor, também um vazio, recebe 422.
5. Uma busca honesta continua funcionando: maiúsculas não fazem diferença, apóstrofos e palavras como `select` são encontrados, uma categoria vazia significa todas, e uma desconhecida dá uma lista vazia. As duas rotas concordam no número.
6. Os seus testes, na pasta `tests`, passam com a sua correção e falham com o `app/plants.py` original ou com o `app/count.py` original. Mantenha um `router` nesses dois arquivos, para o verificador poder devolver os antigos.

## Início

Execute os dois comandos na pasta do guia, com o ambiente do seu Stockgate ativo. O primeiro cria o projeto ao lado do guia. O segundo o verifica quantas vezes você quiser, e nunca o muda:

```bash
python practice/exercise.py start m09/search-without-injection ../search-without-injection
python practice/exercise.py check m09/search-without-injection ../search-without-injection
```

Na pasta nova, `python -m app` inicia o serviço em `http://127.0.0.1:8010`, e Ctrl+C o para. O que ele salva fica na pasta `data`. Pare o serviço e apague essa pasta para começar de novo.

Os seus testes rodam com `python -m pytest -q`. O arquivo `tests/conftest.py` já tem um `client`. Para uma primeira olhada, abra este endereço no navegador e depois troque `rose` por um texto seu:

```text
http://127.0.0.1:8010/plants?term=rose
```

Faça uma lista dos textos do visitante que chegam ao SQL, nos dois arquivos, antes de escrever o primeiro teste. São seis.

## O que o verificador vê

O verificador envia aspas, comentários, curingas e escolhas que não existem para as duas rotas, e depois busca como um visitante honesto. Quando tudo passa, ele roda os seus testes, e roda de novo com cada arquivo original no lugar.

Ele não vê se a consulta é fácil de ler, se a próxima rota também vai estar certa, nem se um teste seu falha pelo motivo que o nome diz. Use a rubrica para isso, e só então abra a [solução](solution/README.pt-BR.md).

## Rubrica

| Critério | Precisa melhorar | Bom | Muito bom |
|---|---|---|---|
| Prova | Um teste com um apóstrofo | Cada lugar das duas rotas tem um teste que falhava antes | Os nomes dos testes dizem o que um visitante alcançaria |
| Causa | Limpa ou dobra caracteres | Valores vão como parâmetros, e colunas vêm do código | Nenhum texto de visitante chega ao texto do SQL, e isso se vê de relance |
| Uma regra só | Cada rota tem as suas condições | As duas rotas usam as mesmas condições | Uma terceira rota as receberia sem copiar |
| Uso honesto | Algum texto honesto parou de funcionar | Apóstrofos, `%` e palavras comuns funcionam | Os testes também protegem o uso honesto |

## Extensões

1. O dono quer buscar no nome e na categoria com o mesmo campo. O que muda, e o que fica?
2. Mesmo com uma consulta perfeita, este serviço consegue ler os telefones dos produtores. Como você limitaria o que o próximo erro pode alcançar?

---

[Guia](../../docs/localized/README.pt-BR.md) · [Solução](solution/README.pt-BR.md) · [Próximo: Pedidos só para o dono](../orders-only-for-their-owner/README.pt-BR.md)

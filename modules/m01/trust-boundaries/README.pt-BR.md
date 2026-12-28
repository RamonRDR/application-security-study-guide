# Fronteiras de confiança

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Marcar onde os dados passam de quem você não controla para quem você controla

## Pré-requisitos

[Desenhar o fluxo de dados](../drawing-the-data-flow/README.pt-BR.md), com os seus fluxos numerados. Se os seus números forem diferentes, use nesta aula o desenho da resposta dela.

## Conceitos

O desenho mostra por onde os dados viajam. Ele não mostra onde o perigo muda. Uma fronteira de confiança é uma linha que você acrescenta onde os dados passam entre quem você não controla e algo que você controla. De um lado da linha, qualquer valor é possível. Do outro, o seu código age como se o valor fosse bom.

Em cada linha, escreva três respostas:

1. **Quem está do outro lado, e o que prova isso?** Um cookie, uma chave, nada.
2. **O que entra?** Tudo o que pode chegar, e não só a forma que você espera.
3. **O que sai, e quem vai ver?** As fronteiras funcionam nos dois sentidos.

Dois tipos de fronteira passam despercebidos, porque nenhum cabo ou firewall os marca:

- **Dentro do processo.** Ana e Bruno usam o mesmo portal e a mesma tabela. A fronteira entre as duas empresas só existe se uma linha de código as comparar.
- **No tempo.** O banco é seu, mas o comentário dentro dele foi escolhido ontem por um visitante. Você controla a caixa, não tudo o que está nela.

## Exemplos

Olhe o F6 de perto. Com o portal rodando, entre como `ana`, abra o pedido 1 e coloque isto em "Address of the carrier":

```text
http://127.0.0.1:8000/health
```

Antes de enviar, preveja: quem vai fazer a requisição para `/health`, o navegador da Ana ou o portal? Depois olhe o terminal do portal.

## Resultados esperados

A página mostra a resposta de `/health`:

```text
{"status":"ok","version":"0.1.0"}
```

O terminal tem as duas requisições. Os números depois do endereço mudam a cada vez:

```text
INFO:     127.0.0.1:36958 - "GET /health HTTP/1.1" 200 OK
INFO:     127.0.0.1:36946 - "POST /orders/1/tracking HTTP/1.1" 200 OK
```

O portal fez a requisição para si mesmo, enquanto ainda respondia à Ana. Na sua máquina, os dois estão no mesmo lugar. Em um servidor real, não: a Ana estaria do lado de fora, e o portal abriria para ela um endereço que só o servidor alcança. A pessoa escolheu o destino, e a requisição partiu do seu lado da linha.

Esta é a linha do F6 na tabela:

| Fluxo | Outro lado, e prova | Entra | Sai |
|---|---|---|---|
| F6 | Qualquer máquina que a pessoa digitou. Sem prova | Qualquer texto, até 20.000 bytes, mostrado à pessoa | Uma requisição feita a partir da posição do servidor |

## Erros comuns

Desenhar uma linha em volta da empresa toda, "dentro é seguro": um funcionário curioso e um parceiro invadido estão dentro. Confiar em um parceiro porque existe um contrato: um contrato não confere uma mensagem. Achar que um campo escondido ou uma conferência no navegador está do seu lado: tudo o que está no navegador fica do outro lado.

## Segurança

Use só o endereço do seu próprio portal neste exemplo. Abrir o endereço de outro sistema a partir do portal é uma requisição que você fez, e ela fica no log do dono com o seu endereço. O módulo M07 corrige essa função.

## Atividade guiada

1. Acrescente a seção `## Trust boundaries`, com uma tabela como a de cima para F1 a F8. Para a prova, ache a função que confere, ou escreva "nenhuma".
2. A fronteira entre a Serra Azul e a Vale Verde fica dentro do portal. Que função tem uma linha que a mantém, e que função deveria ter e não tem?
3. Há uma porta que não está no seu desenho, porque o FastAPI cria algumas páginas por conta própria. Com o portal rodando, execute o comando abaixo em outro terminal. Ele não faz login. Quem deveria ver essa página em um portal real?

```bash
python -c "import urllib.request as r; print(r.urlopen('http://127.0.0.1:8000/docs').status)"
```

Compare com a [resposta](../answers/README.pt-BR.md#fronteiras-de-confiança).

## Resumo

Uma fronteira é onde o seu código passa a acreditar em um valor de outra pessoa. Para cada uma, escreva quem está lá, o que prova isso, o que entra e o que sai. Procure as fronteiras que nenhum fio mostra: entre duas empresas na mesma tabela, e entre ontem e hoje.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Desenhar o fluxo de dados](../drawing-the-data-flow/README.pt-BR.md) · [Próxima: Encontrar ameaças com STRIDE](../finding-threats-with-stride/README.pt-BR.md)

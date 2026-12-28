# Endereços vindos de visitantes

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Provar um SSRF e ver por que recusar uma lista de endereços ruins não basta

## Pré-requisitos

[Arquivos compactados](../archives-and-their-contents/README.pt-BR.md). Volte para `my-stockgate` no primeiro exemplo.

## Conceitos

A página de um pedido tem um campo "Address of the carrier". O portal abre esse endereço e mostra o texto. No M01 você viu o problema: a pessoa escolhe o endereço, e o **servidor** vai até lá. O servidor alcança lugares que a pessoa não alcança: outros programas da mesma máquina, a rede interna e, em muitas nuvens, o endereço `169.254.169.254`, que pode dar credenciais da máquina. Isso é SSRF, falsificação de requisição do lado do servidor.

A primeira ideia de muitas equipes é uma lista de endereços ruins: recusar `127.0.0.1`, `10.` e `192.168.`. Ela falha por quatro motivos:

- **Um lugar tem muitos nomes.** `localhost` é a mesma máquina, e `2130706433` também, o mesmo número escrito sem pontos.
- **Um nome leva aonde o dono quer.** Qualquer pessoa pode comprar um domínio e apontá-lo para `127.0.0.1`.
- **Um endereço bom pode responder "vá para lá".** O cliente segue o redirecionamento, e ninguém confere o segundo endereço.
- **A resposta pode mudar.** O nome dá um número público quando você confere e um interno um instante depois, quando você chama.

## Exemplos

Primeiro, a prova no seu portal. Ao lado de `my-stockgate`, crie uma pasta `my-internal`, com um arquivo `note.txt` que tem o texto `for the staff only`. Em outro terminal, entre nessa pasta e inicie um pequeno servidor seu, que só esta máquina deveria alcançar:

```bash
python -m http.server 9000 --bind 127.0.0.1
```

Inicie o portal, abra o pedido 1 como `ana` e ponha cada endereço no campo:

```text
http://127.0.0.1:9000/note.txt
http://localhost:9000/note.txt
http://2130706433:9000/note.txt
```

Agora o filtro. Copie a prática, a partir da pasta que contém `application-security-study-guide`:

```bash
cp -r application-security-study-guide/practice/m07/addresses-from-visitors my-filter
cd my-filter
python try_addresses.py
```

O programa inicia dois servidores em `127.0.0.1`: INSIDE, que ninguém deveria alcançar, e OUTSIDE, que faz o papel da transportadora. Os nomes `carrier.example`, `inside.example` e `changing.example` existem só no programa, e nenhuma chamada sai da sua máquina. Este é o filtro:

```python
FORBIDDEN = ("127.0.0.1", "10.", "192.168.", "169.254.")


def allowed(address):
    """The first idea of many teams: a list of bad texts."""
    return not any(text in address for text in FORBIDDEN)
```

Na lista `ADDRESSES`, acrescente `http://localhost:INSIDE/`, `http://2130706433:INSIDE/` e `http://inside.example:INSIDE/` e execute de novo.

## Resultados esperados

No portal, os três endereços mostram `for the staff only`. O log do seu pequeno servidor tem as três visitas, e elas vieram do portal, não do navegador. No Windows, o terceiro pode não responder, porque o sistema não lê um número inteiro como endereço. Tente `http://LOCALHOST:9000/note.txt` ali: outro texto, e o mesmo lugar. O filtro recusa só o endereço que conhece:

```text
http://carrier.example:OUTSIDE/        the page of the carrier
http://127.0.0.1:INSIDE/               refused by the filter
http://localhost:INSIDE/               INSIDE: only for this machine
http://2130706433:INSIDE/              INSIDE: only for this machine
http://inside.example:INSIDE/          INSIDE: only for this machine
```

## Erros comuns

Acrescentar `localhost` e o número à lista: o terceiro endereço ainda passa, e sempre falta o próximo. Recusar só o que "parece interno" no texto: o texto não é o destino. Mostrar um erro diferente para uma porta fechada: isso conta ao atacante que programas existem, mesmo sem nenhum conteúdo. "Address already in use": outro programa usa a porta 9000, então escolha outra.

## Segurança

Use só os servidores que você iniciou. Não tente `169.254.169.254` nem endereços da sua rede a partir de um serviço real: a requisição é real, e a resposta pode ter credenciais reais. Pare o seu pequeno servidor quando terminar, com Ctrl+C.

## Atividade guiada

1. Escreva um `allowed` melhor: encontre os números por trás do nome com `socket.getaddrinfo` e aceite só se todos tiverem `is_global` em `ipaddress`. Quais dos cinco endereços passam agora?
2. Derrote o seu filtro novo de duas maneiras. OUTSIDE tem uma página `/moved`, e `changing.example` dá outro número a cada pergunta. Diga que tipo de erro cada uma mostra.
3. No portal, ponha `file://` e o caminho completo do seu `note.txt` no campo, como `file:///home/you/my-internal/note.txt`. Preveja o resultado. O que ele diz sobre a função `tracking`?

Compare com a [resposta](../answers/README.pt-BR.md#endereços-vindos-de-visitantes).

## Resumo

Quando um visitante escolhe um endereço, o seu servidor vai até lá com o acesso dele. Uma lista de endereços ruins perde, porque nomes, números, redirecionamentos e tempo oferecem mais caminhos do que qualquer lista tem. A próxima aula inverte a pergunta: de que endereços o portal precisa?

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Arquivos compactados](../archives-and-their-contents/README.pt-BR.md) · [Próxima: Um cliente externo seguro](../a-safe-outgoing-client/README.pt-BR.md)

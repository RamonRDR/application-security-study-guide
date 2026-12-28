# Manter o modelo atualizado

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Atualizar o modelo de ameaças quando uma mudança traz uma entrada, um armazenamento ou um parceiro

## Pré-requisitos

[Requisitos de segurança](../security-requirements/README.pt-BR.md), com as sete seções de `threat-model.md` prontas.

## Conceitos

Um modelo de ameaças começa a envelhecer no dia em que fica pronto. A solução comum, "rever tudo uma vez por ano", falha duas vezes: as mudanças do ano chegam sem perguntas, e a revisão é tão longa que ninguém faz. Sai mais barato fazer três perguntas em cada mudança, antes do código:

1. **Uma entrada nova?** Um endereço, um campo, um arquivo ou uma mensagem que não existia antes.
2. **Um armazenamento novo?** Dados que passam a ser guardados, ou que agora ficam em mais um lugar.
3. **Uma pessoa ou um parceiro novo?** Alguém que agora consegue fazer algo que antes não conseguia.

Três vezes "não" encerra a conversa em um minuto. Um "sim" significa: desenhe o fluxo novo, faça as seis perguntas só ali, ordene as ameaças novas e escreva os requisitos. O modelo muda no mesmo pull request que o código, para que quem revisa um revise o outro.

Outros eventos também abrem o modelo: um incidente, uma falha que alguém achou, um parceiro que sai e a data de um risco aceito.

## Exemplos

A Nortefrio propõe: "os fornecedores vão ver os pedidos em um aplicativo de celular". Parece só uma tela nova. Faça as três perguntas antes de continuar.

## Resultados esperados

| Pergunta | Resposta | O que entra no modelo |
|---|---|---|
| Entrada | Sim. Um endereço que responde com os pedidos como dados, e não como página | Um fluxo novo. Ameaça: a resposta leva campos que a tela não mostra, e o dono do celular os lê |
| Armazenamento | Sim. O celular guarda a sessão e talvez os últimos pedidos | Ameaça: quem acha um celular perdido lê os preços, e o dono não tem como encerrar aquela sessão |
| Pessoa ou parceiro | Sim, se houver notificações: um serviço de outra empresa leva o texto até o celular | Ameaça: "Order 3: 48000 cents" passa por esse serviço e aparece em uma tela bloqueada |

Dois requisitos saem antes de qualquer código: "uma pessoa consegue encerrar, de outro aparelho, a sessão de um celular perdido" e "uma notificação diz que um pedido mudou, e nunca o preço". O segundo é uma frase hoje. Depois do lançamento, é uma mudança em um aplicativo que as pessoas já instalaram.

## Erros comuns

Perguntar depois que o código está pronto: a resposta vai ser "agora é tarde". Abrir o modelo inteiro a cada mudança: as pessoas param de perguntar. Esquecer o que sai: quando uma função é removida, tire também o fluxo, a chave e as ameaças dela. Acreditar que existe um modelo completo: agora você vai medir o contrário.

## Segurança

A comparação abaixo é um jeito de aprender, e não uma corrida. Em uma equipe real, uma ameaça que ninguém viu é uma pergunta para o processo, "que pergunta não fizemos?", e nunca uma busca por culpados. Pessoas com medo escondem o que acham.

## Atividade guiada

1. A proposta é: "um fornecedor pode convidar colegas da mesma empresa, com um link que o portal envia por e-mail". Faça as três perguntas e acrescente ao seu modelo o fluxo novo, pelo menos três ameaças e dois requisitos.
2. Agora abra a lista. O comando abaixo mostra as 22 falhas. Para cada uma, escreva "sim" se o seu modelo tem essa ameaça e aponta para esse lugar, "em parte" se tem a ameaça mas por outro caminho, ou "não". Se um nome não estiver claro, procure a marca dele em `stockgate/0.1`.
3. Para cada "não", escreva que pergunta teria achado a falha. Há algo no seu modelo que não está na lista?

```bash
python -c "import json; print(*(f['module'] + ' ' + f['id'] for f in json.load(open('../application-security-study-guide/stockgate/flaws.json'))), sep='\n')"
```

Compare com a [resposta](../answers/README.pt-BR.md#manter-o-modelo-atualizado) e guarde o arquivo: cada um dos próximos módulos resolve algumas das linhas dele.

## Resumo

Em cada mudança, pergunte se há uma entrada nova, um armazenamento novo ou uma pessoa ou parceiro novo. Se houver, modele só essa parte, no mesmo pull request. Um modelo não acha todas as falhas. Ele diz onde procurar, e cada falha que ele perdeu dá a você uma pergunta melhor.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Requisitos de segurança](../security-requirements/README.pt-BR.md)

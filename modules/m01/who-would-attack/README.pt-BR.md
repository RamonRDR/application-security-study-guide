# Quem atacaria

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Descrever possíveis atacantes pelo que querem e pelo que já conseguem fazer

## Pré-requisitos

[O que vale proteger](../what-is-worth-protecting/README.pt-BR.md), com a seção "Assets" em `threat-model.md`.

## Conceitos

"Um hacker" não é uma resposta útil para "quem atacaria?". Ela não diz o que a pessoa quer nem de onde parte, então qualquer defesa parece boa. Descreva cada atacante com três fatos:

1. **O que quer.** Em geral, um dos seus ativos, ou dinheiro, ou uma máquina para usar em outra coisa.
2. **O que já consegue fazer.** Um login, uma chave, conhecimento do sistema, um lugar na mesma rede.
3. **O que faria desistir.** O tempo, o custo ou a chance de ser descoberto.

O segundo fato é o que mais muda as coisas. Um login melhor barra um desconhecido e não faz nada contra um fornecedor que já tem o dele. Para essa pessoa, a porta está aberta de propósito, e a defesa precisa estar do lado de dentro.

Anote também os limites. Uma empresa pequena não planeja o portal contra o serviço secreto de um país, e dizer isso faz parte do modelo.

## Exemplos

Dois atacantes do Stockgate:

| Atacante | Quer | Já consegue | Desiste quando |
|---|---|---|---|
| Um fornecedor concorrente | Os preços da outra empresa e uma posição melhor para os próprios pedidos | Entrar e enviar qualquer endereço e qualquer campo, não só o que a página mostra | Ser descoberto custaria o contrato |
| Um desconhecido com uma ferramenta automática | Qualquer conta ou qualquer máquina. Nunca ouviu falar da Nortefrio | Chegar às páginas sem login, milhares de vezes, com listas de senhas comuns | O próximo alvo é mais fácil |

Decida antes de continuar: o portal não guarda nenhum registro que ligue uma pessoa aos pedidos que ela abriu. Qual dos dois isso ajuda mais?

## Resultados esperados

Ajuda o fornecedor. A última coluna diz que essa pessoa teme ser descoberta, e sem registro não há o que temer. O desconhecido não se importa, porque ninguém sabe quem ele é, com ou sem registro. O que atrapalha o desconhecido é um limite de tentativas.

Assim, a descrição já aponta para duas defesas diferentes, antes de alguém ler uma linha de código.

## Erros comuns

Descrever uma pessoa real, como "o Bruno é desonesto": descreva uma posição, "um fornecedor concorrente", porque o próximo terá outro nome. Contar só quem é de fora: muitas perdas começam com um login válido. Dar todos os poderes a um atacante: assim nenhuma defesa faz sentido. Esquecer os enganos: um funcionário cansado que envia o arquivo errado não quer nada, e a perda é a mesma.

## Segurança

Modelar alguém de dentro não é uma acusação. Em uma equipe real, escreva posições e nunca nomes, e explique isso antes de mostrar a tabela. Não investigue nem teste um colega: isso precisa da permissão que você estudou em [Permissão e limites](../../m00/permission-and-limits/README.pt-BR.md), e de mais gente além de você.

## Atividade guiada

1. Acrescente a seção `## Attackers` com as duas linhas acima e mais três: um ex-funcionário, um funcionário curioso e um parceiro que teve o sistema invadido (a transportadora ou o sistema de contabilidade). Para preencher "já consegue", veja o que a `carla` vê e leia `app/partners.py`.
2. Um colega propõe só uma melhoria para o próximo mês: uma segunda etapa no login, com um código do celular. Para cada um dos cinco, diga se ajuda e por quê.
3. Escreva um atacante que este modelo não vai considerar, com o motivo.

Compare com a [resposta](../answers/README.pt-BR.md#quem-atacaria).

## Resumo

Descreva um atacante pelo que quer, pelo que já consegue fazer e pelo que o faz desistir. Quem já está dentro pede defesas diferentes de quem está fora. Anote também quem você decidiu não considerar.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: O que vale proteger](../what-is-worth-protecting/README.pt-BR.md) · [Próxima: Desenhar o fluxo de dados](../drawing-the-data-flow/README.pt-BR.md)

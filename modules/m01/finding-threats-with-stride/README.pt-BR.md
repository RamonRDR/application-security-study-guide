# Encontrar ameaças com STRIDE

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Fazer as seis perguntas do STRIDE em cada fronteira e anotar as ameaças

## Pré-requisitos

[Fronteiras de confiança](../trust-boundaries/README.pt-BR.md), com a tabela das fronteiras. Como leitura opcional, há uma [lista de riscos comuns de uma API](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m05/api-security-risks/README.pt-BR.md).

## Conceitos

"O que pode dar errado aqui?" é uma pergunta aberta demais, e as pessoas respondem com o último ataque sobre o qual leram. STRIDE é uma lista de seis perguntas criada na Microsoft, que [a descreve aqui](https://learn.microsoft.com/azure/security/develop/threat-modeling-tool-threats). Cada letra é algo que pode dar errado, e cada uma quebra algo que você quer que seja verdade:

| Letra | Pergunta na fronteira | O que ela quebra |
|---|---|---|
| **S**poofing (falsificação de identidade) | Alguém consegue se passar por outra pessoa ou sistema? | Sabemos quem é |
| **T**ampering (adulteração) | Alguém consegue mudar o que não deveria? | O dado está certo |
| **R**epudiation (repúdio) | Alguém consegue fazer algo e negar depois? | Conseguimos mostrar o que aconteceu |
| **I**nformation disclosure (vazamento) | Alguém consegue ler o que não deveria? | Só as pessoas certas leem |
| **D**enial of service (interrupção) | Alguém consegue parar o serviço para os outros? | Funciona quando precisamos |
| **E**levation of privilege (aumento de privilégio) | Alguém consegue fazer mais do que o papel permite? | Cada um faz só a sua parte |

Pegue uma fronteira, faça as seis perguntas e passe para a próxima. Escreva cada ameaça em uma frase com um atacante, uma ação e um ativo, e dê um número. "Injeção de SQL" não é uma ameaça: é um jeito de fazer algo. "Um fornecedor lê os preços de um concorrente" é uma ameaça, e continua verdadeira mesmo que você ainda não saiba o jeito.

Uma ameaça pode caber em duas letras. Não discuta qual é a certa. As letras servem para fazer você perguntar, não para organizar um arquivo.

## Exemplos

Faça as seis perguntas no F5, onde a transportadora envia o aviso de uma entrega. Esta é a função inteira, sem a marca. Tente responder antes de ler a tabela:

```python
@router.post("/webhooks/deliveries")
def delivery(db: Database, notice: Delivery) -> dict[str, str]:
    """The carrier calls this address when a delivery changes."""
    db.execute("UPDATE orders SET status = ? WHERE id = ?", (notice.status, notice.order))
    return {"status": "received"}
```

## Resultados esperados

| Letra | Resposta no F5 |
|---|---|
| S | **T1.** Qualquer pessoa envia um aviso como se fosse a transportadora, e um pedido que nunca saiu parece entregue |
| T | A transportadora de verdade marca o pedido errado, até um que ainda está `open` e que ninguém aprovou. Uma nota ao lado da T1 |
| R | A transportadora diz "nunca enviamos esse aviso", e o portal não guardou nada para responder. Outra nota |
| I | Nenhuma encontrada. A resposta é igual para um pedido que existe e para um que não existe |
| D | Muitos avisos ao mesmo tempo deixam o portal lento. É possível em qualquer entrada, então escreva uma vez, para o portal todo |
| E | Uma pessoa sem login muda o status de um pedido, o que nem um fornecedor pode fazer. O mesmo que a T1 |

Seis perguntas deram uma ameaça forte, algumas notas e um "nenhuma encontrada" honesto. Isso é normal, e vale escrever o "nenhuma encontrada", porque mostra que alguém perguntou.

## Erros comuns

Preencher seis células à força: uma ameaça fraca esconde uma forte. Escrever a correção no lugar da ameaça, como "não há assinatura": a ameaça é o que alguém faz sem ela. Parar para testar cada ideia: primeiro escreva, depois teste. Perguntar só sobre o visitante: no F6, quem sai é o próprio portal.

## Segurança

Esta aula é só pensar e escrever. Você pode fazer isso para um sistema em que trabalha, no papel e com a sua equipe. Testar se uma ameaça é real é outra etapa, e precisa da permissão do dono.

## Atividade guiada

1. Acrescente a seção `## Threats`, com a T1. Faça as seis perguntas no F2, o fornecedor. É a fronteira mais movimentada, então espere pelo menos uma ameaça para quase todas as letras.
2. Faça o mesmo no F6, o endereço de rastreamento.
3. Ache a ameaça mais forte do F1 e a mais forte do F4, pensando nos atacantes da sua tabela.

Faça isso sem abrir os ataques do guia. Compare com a [resposta](../answers/README.pt-BR.md#encontrar-ameaças-com-stride).

## Resumo

STRIDE são seis perguntas que você faz em cada fronteira: fingir, mudar, negar, ler, parar, fazer mais. Escreva cada ameaça com um atacante, uma ação e um ativo, e dê um número. "Nenhuma encontrada" também é uma resposta.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Fronteiras de confiança](../trust-boundaries/README.pt-BR.md) · [Próxima: Ordenar por risco](../ordering-by-risk/README.pt-BR.md)

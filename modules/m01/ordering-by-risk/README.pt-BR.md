# Ordenar por risco

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Ordenar as ameaças pelo impacto e pela facilidade do ataque, com o motivo por escrito

## Pré-requisitos

[Encontrar ameaças com STRIDE](../finding-threats-with-stride/README.pt-BR.md), com a sua lista de ameaças. As tabelas usam os números T1 a T12 da resposta dela. Como leitura opcional: [escolher testes pelo risco](https://github.com/RamonRDR/software-testing-study-guide/blob/v1.0.0/modules/m08/risk-based-strategy/README.pt-BR.md).

## Conceitos

Você tem doze ameaças e uma semana. Algo vai ter que esperar, e, se ninguém escolher, escolhe quem fala mais alto. Dê a cada ameaça dois níveis, alto, médio ou baixo, e escreva o motivo ao lado de cada um.

- **Impacto.** Olhe a sua tabela de ativos: que célula se perde, para quantas empresas, e dá para desfazer? Um portal que parou pode voltar. Um preço que um concorrente leu não é mais segredo.
- **Facilidade.** Olhe a sua tabela de atacantes: do que eles precisam que ainda não têm? Conte fatos: um login, uma ferramenta especial, um segredo, a ajuda de outra pessoa, sorte.

O motivo vale mais que o nível. "Alto" não dá para discutir. "Alto, porque só precisa de um login e de um campo a mais" dá para conferir, e alguém que sabe mais pode corrigir. Por isso também, não multiplique pontos até chegar a um número com casas decimais: ele parece medido e continua sendo a sua opinião.

Depois escolha uma de [quatro decisões](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) para cada ameaça:

| Decisão | O que significa | O custo |
|---|---|---|
| Reduzir | Deixar mais difícil ou menos danoso, com uma mudança no sistema | Trabalho agora e cuidado depois |
| Evitar | Tirar a função que traz a ameaça | Alguém perde a função |
| Transferir | Passar a tarefa a outra empresa, com um contrato | Você continua respondendo aos seus clientes |
| Aceitar | Não fazer nada, de propósito | Pode acontecer. Alguém assina, e há uma data para olhar de novo |

Aceitar é uma decisão do dono do negócio, e não de quem programa e está sem tempo. Esquecer não é aceitar.

## Exemplos

Três ameaças da lista:

| Ameaça | Impacto | Facilidade | Decisão |
|---|---|---|---|
| T5, vira funcionário | Alto: os preços e documentos de todas as empresas | Alta: um login e um campo a mais | Reduzir, primeiro |
| T9, enche o disco | Médio: o portal para por horas, e nenhum dado é lido ou mudado | Alta: um login e arquivos grandes | Reduzir, depois das que expõem dados |
| T11, páginas lentas | Baixo: os outros esperam alguns segundos | Média: um login, uma página lenta e muitas requisições juntas | Aceitar por seis meses, com a assinatura da direção da Nortefrio |

Agora chega um fato novo: no último dia de cada mês, todo fornecedor precisa enviar uma nota pelo portal antes das 18h, ou o pagamento espera mais um mês. Que linha muda?

## Resultados esperados

A T9 sobe para impacto alto: um fornecedor que enche o disco nesse dia atrasa o pagamento de todos os outros. A T11 também merece outro olhar, porque "alguns segundos" em um dia calmo não é o mesmo que na última hora. O portal não mudou. O negócio mudou, e, como os motivos estavam escritos, é fácil ver qual deixou de ser verdadeiro.

## Erros comuns

Tudo é alto: compare as linhas em pares e pergunte "se eu só pudesse corrigir uma, qual seria?". Dar facilidade baixa porque "ninguém pensaria nisso": o atacante tem tempo e as mesmas páginas que você. Decidir por conta própria o que o negócio aceita. Baixar um risco porque a correção é difícil: o tamanho da correção é outro fato, então escreva em outra coluna.

## Segurança

Para saber se um ataque é fácil, raciocine a partir do código ou tente na sua própria cópia com a menor prova. Nunca meça a facilidade em um sistema em uso: encher um disco para ver se enche é o próprio ataque.

## Atividade guiada

1. Acrescente a seção `## Risks`, com impacto, facilidade, motivos e decisão para todas as suas ameaças, ou para T1 a T12.
2. Escreva as três primeiras em ordem, com uma frase para cada par: por que a primeira vem antes da segunda, e a segunda antes da terceira.
3. Para a T10, escreva o que seriam "reduzir", "evitar" e "aceitar" na prática. Qual você defenderia?

Compare com a [resposta](../answers/README.pt-BR.md#ordenar-por-risco).

## Resumo

Ordene pelo impacto e pela facilidade, em três níveis, com o motivo ao lado de cada um. Depois decida: reduzir, evitar, transferir ou aceitar. Um motivo escrito pode ser conferido e corrigido, e mostra que linha mudar quando o negócio muda.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Encontrar ameaças com STRIDE](../finding-threats-with-stride/README.pt-BR.md) · [Próxima: Requisitos de segurança](../security-requirements/README.pt-BR.md)

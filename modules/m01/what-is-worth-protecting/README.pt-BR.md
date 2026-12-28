# O que vale proteger

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Listar o que o portal protege e quanto custaria cada perda

## Pré-requisitos

[Provar, corrigir e conferir](../../m00/prove-fix-and-check/README.pt-BR.md), com a sua pasta `my-stockgate`.

## Conceitos

No M00 você tinha uma lista de falhas. Um sistema real vem sem ela. Antes de procurar falhas, você precisa saber o que doeria, quem tentaria e por onde entraria. Esse trabalho se chama modelagem de ameaças e responde a [quatro perguntas](https://github.com/adamshostack/4QuestionFrame/blob/main/README.md) propostas por Adam Shostack: em que estamos trabalhando, o que pode dar errado, o que vamos fazer a respeito e fizemos um bom trabalho?

Você vai escrever as respostas em um arquivo, `threat-model.md`, com uma seção para cada aula. O portal não muda neste módulo. **Deixe `flaws.json` e `attacks.py` fechados até a última aula**, em que você vai comparar. O código ainda tem as marcas `PLANTED FLAW`. Quando encontrar uma, não copie: escreva o que o portal faz, com as suas palavras.

Comece pelos ativos. Um ativo é algo que faria falta para a empresa ou para uma pessoa. Pode ser um dado, mas também uma função que precisa funcionar ou uma crença que precisa ser verdadeira, como "um preço aprovado foi mesmo aprovado". Para cada ativo, pergunte sobre três perdas:

- **Ler:** o que acontece se a pessoa errada ler? É uma perda de confidencialidade.
- **Mudar:** o que acontece se a pessoa errada mudar? É uma perda de integridade.
- **Parar:** o que acontece se ele sumir ou não responder? É uma perda de disponibilidade.

Escreva quem sai prejudicado e como. "Seria ruim" não ajuda ninguém a escolher. E não invente um valor em dinheiro que ninguém mediu.

## Exemplos

Um bom começo é o que o sistema guarda. Execute o portal uma vez, para a pasta `data` existir, e pergunte ao banco quais são as tabelas:

```bash
python -m sqlite3 data/stockgate.db "SELECT name FROM sqlite_master WHERE type = 'table'"
python -m sqlite3 data/stockgate.db "SELECT * FROM orders"
```

## Resultados esperados

Com os dados novos, a resposta é:

```text
('people',)
('sessions',)
('reset_codes',)
('mail',)
('orders',)
('comments',)
(1, 'Serra Azul', 'Paper boxes', 12000, 'approved')
(2, 'Serra Azul', 'Packing tape', 3500, 'open')
(3, 'Vale Verde', 'Wooden pallets', 48000, 'approved')
(4, 'Vale Verde', 'Labels', 1900, 'open')
```

Uma linha de `orders` já tem dois ativos, porque o preço e a aprovação se perdem de formas diferentes:

| Ativo | Se a pessoa errada ler | Se a pessoa errada mudar | Se parar |
|---|---|---|---|
| Preços de cada empresa | Um concorrente oferece um pouco menos e ganha o próximo pedido | A Nortefrio paga um valor errado | As pessoas pedem os preços por telefone. Lento, mas possível |
| Aprovação de um pedido | Pouco: o fornecedor já sabe | Algo que ninguém aprovou é comprado | Os pedidos novos esperam |

A pior coluna não é a mesma nas duas linhas. É por isso que se pergunta três vezes.

## Erros comuns

Listar tecnologia: "o servidor" e "o banco" são lugares, e o que importa é o que eles guardam. Listar só dados: um portal fechado no dia das entregas também causa prejuízo. Escrever "alto" em todas as células: assim a tabela não escolhe nada. Esquecer as pessoas: o telefone é da Ana, não da Nortefrio.

## Segurança

Um modelo de ameaças diz onde um sistema é fraco. Para um sistema real, guarde onde só a equipe consiga ler e nunca coloque dados reais nos exemplos. O seu é sobre um portal fictício, então você pode mostrá-lo a qualquer pessoa.

## Atividade guiada

1. Crie `my-stockgate/threat-model.md` com este começo e copie a tabela com as duas linhas:

```markdown
# Threat model of Stockgate

Version of the portal: 0.1, with two fixes

## Assets
```

2. Use o portal como `ana` e como `carla`, abra todas as páginas e olhe as outras tabelas. Acrescente pelo menos quatro ativos, com as três perdas de cada um. Um deles não pode estar em uma tabela do banco.
3. Marque em negrito a pior célula de cada linha. Depois escolha o ativo que você protegeria primeiro e escreva o motivo em uma frase.

Compare com a [resposta](../answers/README.pt-BR.md#o-que-vale-proteger).

## Resumo

Um ativo é o que faria falta para alguém: um dado, uma função ou algo que precisa ser verdadeiro. Pergunte o que se perde quando a pessoa errada lê, muda ou para, e diga quem sai prejudicado. A pior resposta mostra de que tipo de proteção o ativo precisa.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Próxima: Quem atacaria](../who-would-attack/README.pt-BR.md)

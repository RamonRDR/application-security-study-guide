# O que é segurança de aplicações

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Diferenciar falha, ameaça e risco com um exemplo de cada

## Pré-requisitos

Ler Python simples e saber o que são uma requisição e um banco de dados. Nada precisa ser instalado para esta aula.

## Conceitos

Um teste comum pergunta: "o programa faz o que deveria?". A segurança de aplicações faz uma segunda pergunta: "o que mais ele faz, quando alguém quer que faça?". A pessoa do outro lado pode ser curiosa, desonesta ou só distraída, e envia requisições que nenhum formulário seu enviaria.

Três palavras costumam ser misturadas. Separe as três, porque cada uma pede uma resposta diferente:

| Palavra | O que é | Pergunta |
|---|---|---|
| Falha | Um ponto fraco do sistema: algo que ele permite e não deveria | O que corrigimos? |
| Ameaça | Algo ruim que alguém poderia fazer ou causar | Do que temos medo? |
| Risco | A chance de a ameaça acontecer, junto com o tamanho do dano | O que corrigimos primeiro? |

A falha está no seu código ou na sua configuração, então você consegue tirá-la. A ameaça está no mundo: o fornecedor desonesto existe mesmo que o seu código seja perfeito. O risco depende dos dois e do que o sistema guarda. A mesma falha é pequena em uma lista de feriados e grave em uma lista de salários.

Não existe "seguro" como estado final. O que você pode dizer com honestidade é quais ataques tentou, em que versão, e que eles pararam de funcionar.

## Exemplos

Um portal tem uma página com o telefone de todas as pessoas. Só os funcionários têm o link no menu. Este é o código da página, resumido:

```python
@router.get("/staff/people")
def staff_people(db, person):
    return db.execute("SELECT name, company, phone FROM people").fetchall()
```

Leia e responda antes de continuar: qual é a falha, qual é uma ameaça e o que decide o risco?

## Resultados esperados

- **Falha:** a função recebe `person` e nunca confere quem é. Qualquer pessoa com login recebe a lista. O menu só esconde o endereço.
- **Ameaça:** um fornecedor digita o endereço e copia os telefones dos concorrentes.
- **Risco:** o ataque é fácil, porque basta um endereço. O dano depende dos dados: aqui, dados pessoais de parceiros. Fácil e danoso ao mesmo tempo, vai para perto do topo da lista.

Essa falha é real. Ela está plantada no projeto deste guia, e você vai prová-la e corrigi-la antes do fim deste módulo.

## Erros comuns

"Somos pequenos demais para sofrer um ataque": muitos ataques são automáticos e não escolhem pelo tamanho. "A página não tem link, então ninguém acha": um endereço pode ser adivinhado, compartilhado ou lido no histórico de um navegador. "Usamos um framework famoso": ajuda, mas ele não sabe que um fornecedor não pode ver os telefones dos outros. Essa regra é sua.

## Segurança

Este guia mostra ataques só para provar que uma falha é real e que a correção funciona. Tudo acontece na sua própria máquina, contra um portal feito para isso. A próxima aula explica por que esse limite não é um detalhe.

## Atividade guiada

Diga se cada frase descreve uma falha, uma ameaça ou um risco. Uma delas mistura duas coisas: separe.

1. Um ex-funcionário quer apagar os pedidos da empresa.
2. O login aceita qualquer quantidade de senhas erradas.
3. É provável que alguém mude um preço depois da aprovação, e cada caso custaria milhares.
4. A página de erro mostra a consulta SQL, e um visitante poderia usá-la para preparar um ataque.

Depois, pense em um programa que você escreveu ou usa e escreva uma falha, uma ameaça e um risco dele. Compare com a [resposta](../answers/README.pt-BR.md#o-que-é-segurança-de-aplicações).

## Resumo

Falha é o que o sistema permite e não deveria. Ameaça é o que alguém poderia fazer. O risco junta chance e dano e dá a ordem do trabalho. A segurança nunca está pronta: diga o que você testou e o que parou.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Próxima: Permissão e limites](../permission-and-limits/README.pt-BR.md)

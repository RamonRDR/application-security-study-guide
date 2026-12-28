# Expressões regulares lentas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Medir uma expressão que uma entrada curta consegue travar e reescrevê-la

## Pré-requisitos

[Desserialização insegura](../unsafe-deserialization/README.pt-BR.md). Esta aula usa um script pequeno e não muda o portal.

## Conceitos

Uma expressão regular também pode ser a falha. Esta, para um telefone, parece razoável:

```text
([0-9]+[ -]?)+
```

Grupos de dígitos, cada um com um separador opcional. O problema é o separador ser opcional. O texto `111` pode ser um grupo de três, ou `1` e `11`, ou `11` e `1`, ou três grupos. Quando o texto termina com um caractere errado, o motor do Python volta e tenta todas as divisões antes de dizer não. Isso é o **backtracking**. Cada dígito novo dobra o número de divisões.

Um texto curto pode então ocupar o processador por horas. O nome desse ataque é ReDoS, uma negação de serviço por expressão regular. No portal, `change_profile` é uma função `async`, então, enquanto a expressão executa, aquele processo não responde a mais ninguém.

Procure uma repetição dentro de outra, ou duas repetições lado a lado que aceitam os mesmos caracteres. A pergunta é: "o mesmo texto pode ser dividido de mais de um jeito?".

## Exemplos

O script `practice/m02/slow-regular-expressions/measure.py` compara aquela expressão com esta:

```text
[0-9]+([ -][0-9]+)*[ -]?
```

Aqui o separador é obrigatório para começar um grupo novo, então só existe um jeito de dividir os dígitos. A entrada é uma fila de dígitos seguida de `x`. O script vai de 14 a 26 dígitos e para na primeira entrada que leva mais de 0,2 segundo.

```bash
python ../application-security-study-guide/practice/m02/slow-regular-expressions/measure.py
```

## Resultados esperados

Uma execução no Linux, com Python 3.12. Os seus tempos serão outros, e o crescimento será parecido:

```text
slow ([0-9]+[ -]?)+
  14 digits:      0.940 ms
  16 digits:      3.930 ms
  18 digits:     15.712 ms
  20 digits:     59.509 ms
  22 digits:    240.446 ms
fast [0-9]+([ -][0-9]+)*[ -]?
  14 digits:      0.004 ms
  16 digits:      0.001 ms
  18 digits:      0.001 ms
  20 digits:      0.001 ms
  22 digits:      0.001 ms
  24 digits:      0.001 ms
  26 digits:      0.002 ms
```

Dois dígitos a mais custam quatro vezes mais. Nesse ritmo, 40 dígitos levariam cerca de 17 horas. Esse número é uma conta, não uma medição, e você não deve tentar confirmá-lo.

As defesas, em ordem:

1. **Limite o tamanho antes da expressão.** É barato e ajuda com toda expressão, mas 22 dígitos já eram demais para a lenta.
2. **Reescreva** para que cada texto tenha uma só divisão.
3. **Não use uma**, se o código ficar mais claro. Muitas vezes `split` e `isdigit` bastam.

O `PHONE` do portal, `[0-9][0-9 -]{2,18}[0-9]`, tem uma só repetição, com um máximo. Ele recusa um texto longo rapidamente.

## Erros comuns

Testar só telefones bons: eles casam na primeira tentativa, e a expressão lenta parece rápida. A entrada que machuca é a que quase casa. Esperar um limite de tempo: o módulo `re` do Python não tem. Copiar uma expressão de uma página porque ela tem muitos votos: meça com um caractere errado no fim.

## Segurança

Mantenha as entradas curtas e aumente devagar, como o script faz. Se uma medição travar, aperte Ctrl+C. Nunca envie um texto assim a um sistema que não é seu: parar um serviço é um dano, mesmo "só para testar".

## Atividade guiada

Três expressões, sempre usadas com `fullmatch`:

```text
A  ([0-9]+)*
B  [0-9 -]+
C  [0-9]+[0-9]+
```

1. Antes de medir, diga para cada uma se os mesmos dígitos podem ser divididos de mais de um jeito.
2. Copie `measure.py` para a sua pasta e coloque cada expressão no lugar de `SLOW`. Quais são lentas?
3. Só para a C, mude `SIZES` para `(1000, 2000, 4000, 8000)`. O que você vê agora?
4. Reescreva A e C para aceitarem os mesmos textos com uma só divisão.

Compare com a [resposta](../answers/README.pt-BR.md#expressões-regulares-lentas).

## Resumo

Uma expressão é lenta quando o mesmo texto pode ser dividido de muitos jeitos e depois não casa. Meça com entradas crescentes que quase casam, limite o tamanho antes e reescreva até haver uma só divisão.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Desserialização insegura](../unsafe-deserialization/README.pt-BR.md) · [Próxima: Erros que falam demais](../errors-that-say-too-much/README.pt-BR.md)

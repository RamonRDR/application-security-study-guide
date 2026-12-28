# Dados que viram código

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Reconhecer a forma que toda injeção tem em comum

## Pré-requisitos

[Manter o modelo atualizado](../../m01/keeping-the-model-alive/README.pt-BR.md) e a sua pasta `my-stockgate`, com o ambiente ativo.

## Conceitos

Muitas vezes um programa escreve um texto para outro programa ler: uma consulta para o SQLite, uma página para o navegador, uma linha para o shell. Quem lê é um **interpretador**: ele procura comandos dentro do texto e obedece. Uma **injeção** acontece quando uma parte que deveria ser só dado é obedecida como comando.

Toda injeção tem a mesma forma:

1. Um texto é montado com duas origens: o seu código e outra pessoa.
2. O texto vai para um interpretador.
3. Nada no texto diz onde a parte da outra pessoa começa e termina.

O terceiro ponto é a causa. O interpretador não sabe quem escreveu cada letra. A correção também é sempre a mesma ideia: enviar o dado separado do comando, ou em um formato que marca os limites dele. Às vezes o mais simples é não usar um interpretador.

## Exemplos

O script `practice/m02/data-that-becomes-code/three_texts.py` comete o mesmo erro com três interpretadores. Cada função `joined` monta um texto só:

```python
eval(f"{weight} * 5")
db.execute(f"SELECT item FROM orders WHERE company = '{company}'")
f"status=open\nnote={note}\n"
```

E cada função `apart` mantém o dado separado:

```python
int(weight) * 5
db.execute("SELECT item FROM orders WHERE company = ?", (company,))
json.dumps({"status": "open", "note": note})
```

Preveja o que cada uma faz com o peso `1 + 1`, com a empresa `O'Brien Papers` e com uma nota que tem uma quebra de linha seguida de `status=approved`. Depois execute na pasta `my-stockgate`:

```bash
python ../application-security-study-guide/practice/m02/data-that-becomes-code/three_texts.py
```

## Resultados esperados

```text
1. Python: weight 1 + 1
   joined: 6
   apart:  ValueError: invalid literal for int() with base 10: '1 + 1'
2. SQL: company O'Brien Papers
   joined: OperationalError: near "Brien": syntax error
   apart:  [('Envelopes',)]
3. Lines: a note with a line break
   joined: {'status': 'approved', 'note': 'Ready'}
   apart:  {'status': 'open', 'note': 'Ready\nstatus=approved'}
```

- **Python:** o `eval` fez uma conta que o visitante escreveu. O resultado, 6, prova que o texto executou, e o `eval` executaria também qualquer outra expressão.
- **SQL:** ninguém atacou. Um nome real tem um apóstrofo, e o apóstrofo terminou o valor antes da hora. Muitas vezes uma injeção aparece primeiro como um defeito estranho.
- **Linhas:** quem lê é só um laço que separa linhas, e isso também é um interpretador. Uma quebra de linha bastou para mudar o status.

## Erros comuns

Procurar caracteres perigosos: o apóstrofo é perigo no SQL, nada em uma página e parte de um nome na vida. Achar que só SQL tem injeção: qualquer formato com regras pode ter. Ver uma f-string e chamar de injeção: pergunte antes quem escreveu cada parte.

## Segurança

Uma conta e um apóstrofo bastam para provar uma injeção. Se `1 + 1` executa, você não precisa apagar um arquivo para saber o que mais executaria.

## Atividade guiada

1. Para cada linha de `my-stockgate`, diga quem escreveu cada parte do texto, que interpretador a lê e se há uma injeção: a consulta em `orders` e a saudação em `profile` (`app/orders.py` e `app/people.py`), e `{{ comment.text|safe }}` em `app/templates/order.html`.
2. A mesma consulta tem `{rule}`. Isso é uma injeção?
3. Um programa escreve `ana;Paper boxes;12000` em um arquivo CSV com `";".join(...)`. Que nome de item quebra o arquivo, e o que você usaria?

Compare com a [resposta](../answers/README.pt-BR.md#dados-que-viram-código).

## Resumo

Duas origens, um texto, um interpretador: essa é a forma de toda injeção. Pergunte quem escreveu cada parte e quem lê o todo. Depois envie o dado separado, ou não use um interpretador.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Próxima: Validar na fronteira](../validating-at-the-border/README.pt-BR.md)

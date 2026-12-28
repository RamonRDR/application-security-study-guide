# Executar comandos do sistema

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Chamar outro programa sem shell e sem deixar uma entrada virar opção

## Pré-requisitos

[Injeção de SQL no portal](../sql-injection-in-the-portal/README.pt-BR.md). Esta aula usa um script pequeno e não muda o portal.

## Conceitos

Às vezes um backend chama outro programa: para converter uma imagem, imprimir uma etiqueta ou fazer um backup. Há dois interpretadores no caminho.

- **O shell** (`sh`, `cmd.exe`) lê uma linha de texto e a separa. Para ele, `&&` começa um segundo comando. No Python, ele só entra quando você pede, com `shell=True` ou `os.system`.
- **O próprio programa** lê os argumentos dele. Por convenção, um que começa com `-` é uma opção. Então um valor pode mudar o que o programa faz, mesmo sem shell.

A primeira defesa é uma lista de argumentos: o Python entrega cada item ao programa, e nenhum shell os lê. A segunda é `--`, que muitos programas entendem como "sem mais opções daqui em diante". Se o programa não tem isso, recuse valores que começam com `-`.

Antes das duas, pergunte se você precisa do outro programa. Uma biblioteca faz o mesmo trabalho sem nenhuma linha de comando.

## Exemplos

Em `practice/m02/running-system-commands`, o programa `labels.py` mostra as etiquetas da Serra Azul que contêm um texto. A opção `--every-company` dele é para os funcionários. O script `find_label.py` o chama de três jeitos:

```python
subprocess.run(f'"{sys.executable}" "{PROGRAM}" {text}', shell=True, ...)
subprocess.run([sys.executable, str(PROGRAM), text], ...)
subprocess.run([sys.executable, str(PROGRAM), "--", text], ...)
```

`sys.executable` é o Python em execução, então o exemplo serve para Linux e Windows. Vá para a pasta do script, preveja cada resultado e execute:

```bash
cd ../application-security-study-guide/practice/m02/running-system-commands
python find_label.py shell "tape && echo this also ran"
python find_label.py list "tape && echo this also ran"
python find_label.py list "--every-company"
python find_label.py separator "--every-company"
```

## Resultados esperados

```text
Serra Azul: Packing tape
this also ran

(nothing found)

Serra Azul: Paper boxes
Serra Azul: Packing tape
Vale Verde: Wooden pallets
Vale Verde: Labels

(nothing found)
```

As linhas em branco separam os quatro comandos. Com o shell, o visitante executou um segundo comando, e poderia ser qualquer comando que o usuário do servidor pode executar. Com a lista, o mesmo texto é só uma busca estranha. Mas a lista não barrou o terceiro comando: o visitante recebeu as etiquetas da concorrente, sem nenhum caractere estranho. Depois do `--`, o programa procura uma etiqueta com o texto `--every-company` e não acha.

Estas saídas são do Linux. As três funções também têm testes, que o projeto executa no Linux e no Windows a cada mudança.

## Erros comuns

Colocar aspas em volta do texto e manter o shell: o visitante pode enviar uma aspa. `shlex.quote` resolve para os shells do Linux e do macOS, não para o `cmd.exe`. Usar `text.split()` para montar a lista: espaços do visitante criam argumentos novos. Chamar um arquivo `.bat` ou `.cmd` no Windows: o sistema pode iniciar um shell mesmo com uma lista, como [a documentação do Python avisa](https://docs.python.org/3/library/subprocess.html). Esquecer o `timeout`: um programa que espera para sempre prende a requisição.

## Segurança

O segundo comando da prova é `echo`, que só mostra um texto. Isso basta. Execute só no seu terminal e nunca coloque o `find_label.py` atrás de um endereço.

## Atividade guiada

Um colega quer que o portal faça uma cópia compactada de um documento. Revise este código:

```python
def pack(folder, name):
    os.system(f"cd {folder} && tar -czf copy.tar.gz {name}")
```

1. Que partes um visitante pode escolher? Dê um nome inofensivo que prova cada um dos dois problemas desta aula.
2. Reescreva com `subprocess.run`, sem shell, sem `cd` e com um limite de tempo.
3. Escreva uma versão que não chama nenhum programa.

Compare com a [resposta](../answers/README.pt-BR.md#executar-comandos-do-sistema).

## Resumo

Prefira uma biblioteca. Se precisar de outro programa, passe uma lista e nunca um shell, coloque `--` antes dos valores de outras pessoas, ou recuse os que começam com `-`, e defina um limite de tempo.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Injeção de SQL no portal](../sql-injection-in-the-portal/README.pt-BR.md) · [Próxima: Templates vindos de usuários](../templates-from-users/README.pt-BR.md)

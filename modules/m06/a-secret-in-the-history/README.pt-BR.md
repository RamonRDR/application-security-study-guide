# Um segredo no histórico

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Encontrar um segredo no código e no histórico do Git e agir na ordem certa

## Pré-requisitos

[Trocar uma chave em uso](../changing-a-key-in-use/README.pt-BR.md) e o Git.

## Conceitos

Você tirou a chave do código e fez um commit. Alguém diz "está corrigido". Mas o Git guarda todas as versões, e esse é o trabalho dele. Quem tem o repositório abre o commit do mês passado e lê a chave. Se o repositório ficou público por um minuto, um programa já pode tê-lo copiado.

A ordem das ações importa mais que a velocidade de cada uma:

1. **Troque o segredo.** Crie outro e faça o antigo parar de funcionar. A partir daqui, o texto no histórico não abre nada. A aula anterior mostrou como.
2. **Confira o uso.** Procure nos logs do serviço quem o usou, desde quando entrou no repositório até parar de funcionar. A resposta diz se há um incidente maior.
3. **Procure os outros.** A mesma pessoa, na mesma semana, pode ter feito o mesmo em outro arquivo ou branch.
4. **Só então, pense no histórico.** Reescrevê-lo muda os commits de todos e não alcança os clones, os forks e os backups. A [documentação do GitHub](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository) também diz para trocar o segredo primeiro, e que depois disso muitas vezes não é preciso reescrever.

Dados que não podem ser trocados são diferentes. Uma lista de telefones no histórico não pode ser "trocada", então ali a reescrita pode valer o custo.

## Exemplos

O script `make_history.py` cria um repositório pequeno com uma chave inventada que alguém "apagou". Execute a partir de `my-stockgate` e entre na pasta nova:

```bash
python ../application-security-study-guide/practice/m06/a-secret-in-the-history/make_history.py ../history-practice
cd ../history-practice
git log --oneline
cat send.py
```

O código está limpo hoje. Todos os segredos inventados da prática começam com `practice-only`. Procure em dois lugares: `git grep` lê os arquivos de agora, e `git log -S` encontra os commits em que mudou o número de vezes que um texto aparece. `--all` inclui todas as branches:

```bash
git grep -n practice-only
git log --all --oneline -S practice-only
```

## Resultados esperados

As datas são fixas, então os seus commits têm os mesmos números:

```text
37b2296 Describe the reports
9b34a39 Remove the key from the code
823dfe2 Explain how to test
9297f80 Send the report of the month
ba04ae6 Start the reports
```

A primeira busca encontra a chave em um arquivo de que ninguém se lembrou, e ela está lá hoje:

```text
notes.txt:1:To test by hand, use the header X-Report-Key: practice-only-blue-otter
```

A segunda encontra quatro commits. Um deles, `1ee8368`, não estava na lista acima:

```text
9b34a39 Remove the key from the code
1ee8368 Try the new server
823dfe2 Explain how to test
9297f80 Send the report of the month
```

## Erros comuns

Procurar só nos arquivos de agora: o caso principal desta aula não aparece. Esquecer o `--all`: a branch que ninguém integrou não aparece. Tornar o repositório privado e parar ali: as cópias feitas antes continuam fora. Reescrever o histórico primeiro: a chave continua funcionando durante todo esse trabalho. "already exists" no script: apague a pasta `history-practice` ou escolha outro nome.

## Segurança

Procure só em repositórios que você pode ler, e nunca teste uma chave que encontrou, nem "para ver se funciona": usá-la é um acesso sem permissão. No relatório, escreva o lugar e as primeiras letras, nunca o valor inteiro. Quando você procura um segredo real, o comando fica no histórico do terminal, então procure uma parte dele.

## Atividade guiada

1. Use `git show` com os números dos commits. Quantos segredos diferentes existem, onde está cada um, e de qual commit até qual cada um esteve no código?
2. Agora você não conhece o prefixo. Encontre os dois com `git log --all --oneline -G "(KEY|PASSWORD|TOKEN)"` e diga o que essa busca encontra sem necessidade e o que ela perde.
3. Preveja o que cada um dos dois últimos comandos mostra e depois execute todos:

```bash
git clone --quiet . ../copy-practice
git branch -D try-new-server
git log --all --oneline -S practice-only-green
git -C ../copy-practice log --all --oneline -S practice-only-green
git show --oneline --stat 1ee8368
```

4. A chave dos relatórios é real, e hoje é sexta-feira, 17h. Escreva as suas cinco primeiras ações, em ordem.

Compare com a [resposta](../answers/README.pt-BR.md#um-segredo-no-histórico).

## Resumo

Um commit que remove um segredo não o remove do passado. Troque o segredo, confira quem o usou, procure outros em todas as branches e só então decida sobre o histórico. Ninguém consegue chamar de volta uma cópia.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Trocar uma chave em uso](../changing-a-key-in-use/README.pt-BR.md) · [Próxima: Guardar menos dados pessoais](../keeping-less-personal-data/README.pt-BR.md)

# Desserialização insegura

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Trocar um formato que pode executar código por um que só carrega dados

## Pré-requisitos

[Templates vindos de usuários](../templates-from-users/README.pt-BR.md). Esta aula usa um script pequeno e não muda o portal.

## Conceitos

Para guardar um objeto em um arquivo, um cookie ou uma fila, o programa o transforma em bytes. Isso é **serialização**. Ler os bytes e montar o objeto de novo é **desserialização**, e aqui está a pergunta: o que os bytes podem pedir?

- **JSON** consegue descrever textos, números, booleanos, `null`, listas e objetos. Não existe um jeito de escrever "chame esta função" nele.
- **pickle**, do Python, consegue guardar quase qualquer objeto. Para isso, os bytes dele são instruções, e uma delas chama uma função. [A documentação dele](https://docs.python.org/3/library/pickle.html) avisa que dados feitos de propósito executam código durante a leitura.

Então `pickle.loads` é um interpretador, e a forma é a que você já conhece. Outros formatos têm o mesmo problema com outros nomes. No YAML, o pacote PyYAML tem `yaml.load`, cujo perigo depende do loader que você escolhe, e [`yaml.safe_load`](https://pyyaml.org/wiki/PyYAMLDocumentation), que aceita só dados simples.

## Exemplos

Imagine que o portal deixa as pessoas exportarem uma busca para um arquivo e importarem depois. O script `practice/m02/unsafe-deserialization/saved_search.py` lê o arquivo de dois jeitos. O primeiro confere o tipo depois de ler:

```python
def read_with_pickle(content):
    saved = pickle.loads(content)
    if not isinstance(saved, dict):
        raise ValueError("not a search")
    return saved
```

Esta classe monta um arquivo que pede uma chamada a `print`:

```python
class Surprise:
    def __reduce__(self):
        return print, ("this ran while the file was being read",)
```

O segundo jeito usa JSON e depois confere o tamanho, os campos e cada valor:

```python
def read_with_json(content):
    if len(content) > 1000:
        raise ValueError("too long")
    saved = json.loads(content)
    if not isinstance(saved, dict) or set(saved) != {"search", "sort"}:
        raise ValueError("wrong fields")
    if not isinstance(saved["search"], str) or len(saved["search"]) > 100:
        raise ValueError("wrong search")
    if saved["sort"] not in SORTS:
        raise ValueError("wrong sort")
    return saved
```

```bash
python ../application-security-study-guide/practice/m02/unsafe-deserialization/saved_search.py
```

## Resultados esperados

```text
a good pickle:
  accepted: {'search': 'tape', 'sort': 'price'}
another pickle:
this ran while the file was being read
  refused: ValueError
a good JSON:
  accepted: {'search': 'tape', 'sort': 'price'}
another JSON:
  refused: ValueError
the pickle as JSON:
  refused: UnicodeDecodeError
```

Repare na ordem do segundo caso. A frase aparece, e só depois a conferência recusa. O arquivo foi recusado, e o código dele já tinha executado. `print` poderia ser qualquer outra função, com as permissões do portal.

O quarto caso mostra por que só o JSON não basta. `price DESC` é um JSON perfeito e uma escolha errada. O formato tira o código, e a validação confere o conteúdo.

## Erros comuns

Conferir depois do `pickle.loads`: tarde demais, como você viu. "O arquivo vem do nosso próprio cache": então a pergunta é quem consegue escrever no cache. Assinar o pickle e aceitá-lo de outros: a assinatura prova quem fez o arquivo, não que ele é inofensivo. Quem tem a chave, ou a rouba, executa código no seu servidor. Assinar só faz sentido quando o seu sistema é quem escreve e lê, e mesmo ali o JSON é um risco menor.

## Segurança

A prova mostra uma frase e para aí. Nunca abra um pickle que você recebeu ou baixou, nem "para ver o que tem dentro": abrir é executar. Modelos de aprendizado de máquina às vezes também são distribuídos nesse formato.

## Atividade guiada

1. Diga se `read_with_json` aceita cada conteúdo e que linha decide: `{"search": "tape", "sort": "price", "role": "staff"}`, `{"search": 7, "sort": "price"}`, `{"search": "' OR 1 = 1 --", "sort": "item"}` e `["tape", "price"]`.
2. A equipe quer guardar também a data da busca. JSON não tem data. Decida como escrever e como conferir na leitura.
3. Um serviço antigo guardou 5000 buscas com pickle no próprio disco, e ninguém mais escreve ali. Planeje a mudança para JSON em três passos.

Compare com a [resposta](../answers/README.pt-BR.md#desserialização-insegura).

## Resumo

Pergunte o que os bytes podem pedir. O pickle consegue chamar funções durante a leitura, então nenhuma conferência posterior ajuda. Use um formato que só carrega dados e depois valide o conteúdo como qualquer outra entrada.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Templates vindos de usuários](../templates-from-users/README.pt-BR.md) · [Próxima: Expressões regulares lentas](../slow-regular-expressions/README.pt-BR.md)

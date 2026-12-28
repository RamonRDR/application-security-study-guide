# Templates vindos de usuários

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Deixar uma pessoa personalizar um texto sem deixar o texto executar

## Pré-requisitos

[Executar comandos do sistema](../running-system-commands/README.pt-BR.md). Volte para a pasta `my-stockgate`.

## Conceitos

Uma pessoa pode escrever uma saudação no perfil, e `{{ company }}` nela vira o nome da empresa. O portal faz isso entregando o texto ao Jinja2, o mesmo motor que monta as páginas.

Uma linguagem de templates é uma pequena linguagem de programação. Ela calcula, repete e lê atributos de objetos. Quem escreve um template escreve um programa que roda no seu servidor. A função precisava de um nome, e o portal deu uma linguagem inteira.

Separe duas coisas:

- **Um valor dentro do seu template** é normal e seguro: você escreveu o template, e a pessoa preenche um espaço.
- **O texto de uma pessoa como template**, em `from_string(text)`, é uma injeção.

O portal usa a sandbox do Jinja2, que bloqueia os atributos mais perigosos. Neste guia, ela só protege a sua máquina durante a prática. O template ainda executa, ainda pode gastar muita memória, e [a documentação do Jinja2](https://jinja.palletsprojects.com/en/stable/sandbox/) diz que a sandbox sozinha não é segurança perfeita.

## Exemplos

Com o portal rodando, salve a saudação `{{ 111 * 111 }}` no perfil da Ana. Depois escreva a regra como um teste:

```python
def test_the_greeting_does_not_run(log_in):
    page = log_in("ana").post("/profile", data={"greeting": "{{ 111 * 111 }} for {{ company }}"}).text
    assert "{{ 111 * 111 }} for Serra Azul" in page
    assert "12321" not in page
```

A correção faz só o que a função prometia. Em `app/people.py`, apague o import de `SandboxedEnvironment` e acrescente, acima de `profile`:

```python
def read_greeting(text: str, company: str) -> str:
    """The only thing that a greeting can do is to show the company."""
    return text.replace("{{ company }}", company)
```

Em `profile`, esta linha ocupa o lugar dos comentários e da sandbox:

```python
    greeting = read_greeting(person["greeting"], person["company"])
```

## Resultados esperados

Antes da correção, o perfil mostra `12321`: o servidor fez a conta. Depois dela, a página mostra o texto `{{ 111 * 111 }}`, e `Hello, Serra Azul!` continua funcionando:

```bash
python ../application-security-study-guide/practice/check.py greeting-runs-as-a-template
```

```text
1 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

A correção também eliminou um defeito: uma saudação com um erro, como `{{ 1`, fazia o perfil responder 500 toda vez. O custo é uma forma mais rígida. `{{company}}`, sem espaços, funcionava antes e agora fica como texto. Em um sistema real, olhe as saudações salvas antes de mudar isso.

## Erros comuns

Recusar `{{`: o Jinja2 também tem `{% %}`, e o verificador usa isso. Usar `text.format(person=person)`: o format do Python também lê atributos, então `{person.__class__}` sai da lista de nomes. Juntar o texto de uma pessoa ao seu template com uma f-string antes de renderizar: é a mesma injeção, uma linha antes.

## Segurança

A multiplicação prova que o texto executa. Pare aí. Procurar uma saída da sandbox não ensina nada sobre a correção, que é não executar o texto.

## Atividade guiada

Os fornecedores pedem um segundo nome, `{{ phone }}`. O script `practice/m02/templates-from-users/greeting.py` tem dois jeitos de preencher uma lista de nomes:

```python
def fill_in_turns(text, values):
    for name, value in values.items():
        text = text.replace("{{ " + name + " }}", value)
    return text


def fill_once(text, values):
    return NAME.sub(lambda found: values.get(found[1], found[0]), text)
```

1. Uma empresa se cadastrou com o nome `{{ phone }} Ltd`. Preveja o que `Hello, {{ company }}!` mostra em cada versão. Execute o script e compare.
2. Que regra deste módulo a primeira versão quebra?
3. Um colega prefere o `string.Template` do Python, com `$company`. Cite uma vantagem e um limite. Experimente com o texto `Hello, $company! It costs $5`.

Compare com a [resposta](../answers/README.pt-BR.md#templates-vindos-de-usuários). O portal só precisa da empresa, então não o mude.

## Resumo

O texto de uma pessoa nunca é o template. Dê a menor função que resolve a necessidade: um nome para trocar, ou uma lista pequena de nomes preenchida em uma só leitura. Uma sandbox limita o dano e não tira a causa.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Executar comandos do sistema](../running-system-commands/README.pt-BR.md) · [Próxima: Desserialização insegura](../unsafe-deserialization/README.pt-BR.md)

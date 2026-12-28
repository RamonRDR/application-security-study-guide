# Uma lista de componentes

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Gerar um SBOM e usá-lo para responder se uma falha nova afeta você

## Pré-requisitos

[Pacotes de que você depende](../packages-you-depend-on/README.pt-BR.md), com `.venv-tools` e o arquivo `old-versions.txt`.

## Conceitos

Sexta-feira, 17h. As notícias falam de uma falha em um pacote que "todo mundo usa", e a direção da Nortefrio pergunta: "Isso nos afeta?" Com um portal, você abre um arquivo. Com dez sistemas, e três versões de cada um ainda em uso em algum lugar, você passa a noite procurando. A pergunta deveria levar um minuto.

Um SBOM, uma lista de materiais de software, é uma lista dos componentes de uma versão de um programa: nome, versão, hashes e um identificador, em um formato que programas leem. Usamos o [CycloneDX](https://cyclonedx.org/) em JSON. Gere a lista quando publicar uma versão e guarde-a junto com essa versão. Uma lista feita hoje a partir da branch principal não diz nada sobre a versão que um cliente instalou em março.

A lista responde "nós temos isso?". Ela não responde:

- **Um atacante consegue chegar até ela?** Esse é o trabalho da aula passada. Quando você sabe a resposta, um documento [VEX](https://cyclonedx.org/capabilities/vex/) conta aos seus clientes, no mesmo tipo de formato, se a falha pode ser explorada no seu produto.
- **O que está fora da lista?** Ela tem o que a ferramenta conseguiu ver. A nossa é feita a partir de `runtime.txt`, então não tem o Python, o SQLite nem o sistema operacional.

## Exemplos

Gere duas listas: uma do seu portal e uma que faz o papel de uma versão antiga ainda em uso:

```bash
.venv-tools/bin/cyclonedx-py requirements requirements/runtime.txt --output-reproducible -o sbom-1.0.json
.venv-tools/bin/cyclonedx-py requirements old-versions.txt --output-reproducible -o sbom-old.json
```

Com `--output-reproducible`, a mesma entrada dá o mesmo arquivo, então uma diferença entre duas listas é uma diferença real. Abra `sbom-1.0.json` e ache o `jinja2`. Este é um componente (encurtado):

```json
{
  "name": "jinja2",
  "purl": "pkg:pypi/jinja2@3.1.6",
  "type": "library",
  "version": "3.1.6"
}
```

Uma pessoa não lê este arquivo, um programa lê. Leia `practice/m08/a-list-of-components/affected.py`. A função mais importante dele compara versões como números:

```python
def number(version):
    """3.1.10 is newer than 3.1.9, and as texts it would be older. A version with letters needs a person."""
    if not re.fullmatch(r"[0-9]+(\.[0-9]+)*", version):
        raise ValueError("I cannot compare the version %r" % version)
    parts = [int(part) for part in version.split(".")]
    while parts and parts[-1] == 0:
        parts.pop()
    return parts
```

Agora pergunte às duas listas sobre a falha do Jinja2, corrigida na 3.1.6:

```bash
python ../application-security-study-guide/practice/m08/a-list-of-components/affected.py jinja2 3.1.6 sbom-1.0.json sbom-old.json
```

## Resultados esperados

```text
sbom-1.0.json: jinja2 3.1.6, not older than 3.1.6
sbom-old.json: jinja2 3.1.5, OLDER than 3.1.6
```

Você tem a resposta para cada versão em um segundo: o portal de hoje não tem a falha, e a versão antiga tem. O portal tem 17 componentes, e o `runtime.in` pede só alguns deles. Os outros vieram com esses, e contam do mesmo jeito.

## Erros comuns

Comparar versões como textos. Gerar a lista uma vez e nunca mais. Guardar só a mais nova, quando versões antigas ainda estão em uso. Ler "is not in the list" como "não nos afeta": o nome pode estar escrito de outro jeito, ou o componente pode estar fora do que a ferramenta vê. Responder "isso nos afeta" só porque o pacote está lá, antes de olhar o alcance.

## Segurança

A lista também ajuda um atacante que quer saber quais pacotes antigos você tem. Entregue-a a clientes que precisam dela e não a sirva em uma página do portal. Escondê-la também não é uma defesa: atualize os pacotes.

## Atividade guiada

1. Hoje alguém publica três falhas inventadas: no `starlette` antes da 1.11.10, no `typing_extensions` antes da 4.9 e no `h11` antes da 0.16.0. Para cada uma, preveja se o seu portal é afetado e depois pergunte ao programa. Em qual delas uma comparação de textos daria a resposta errada?
2. Alguém publica uma falha no SQLite. Pergunte ao programa sobre `sqlite`. O que a resposta dele quer dizer, e como você descobre a versão que o portal usa?
3. Escreva a resposta para a direção sobre a falha do Jinja2, em no máximo quatro frases, para alguém que não programa.

Compare com a [resposta](../answers/README.pt-BR.md#uma-lista-de-componentes).

## Resumo

Um SBOM é a lista de componentes de uma versão publicada. Guarde uma para cada versão e deixe um programa comparar os números. A lista diz o que você tem. O alcance, e o que a ferramenta não conseguiu ver, ainda precisam de uma pessoa.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Pacotes de que você depende](../packages-you-depend-on/README.pt-BR.md) · [Próxima: Verificações de segurança no pipeline](../security-checks-in-the-pipeline/README.pt-BR.md)

# Dependências e ferramentas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Os comandos que procuram falhas no código, nos pacotes e no histórico, e o que cada um não consegue ver.

## Security Regression Test

Um teste que envia o ataque e só passa quando o portal o recusa. A falha não consegue voltar sem alguém perceber.

**Forma**

```python
def test_the_attack_is_refused(client):
    answer = client.get("/the/attack")
    assert answer.status_code == expected
    assert "the protected text" not in answer.text
```

**Exemplo**

```bash
python -m pytest -q
```

**Cuidado:** Veja-o falhar antes da correção. Um teste que nunca ficou vermelho pode não conferir nada, ou ser recusado por outro motivo.

**Aprenda:** [Seu primeiro teste de segurança](../../modules/m00/your-first-security-test/README.pt-BR.md) · [Documentação](https://docs.pytest.org/en/stable/how-to/assert.html)

## bandit

Lê código Python sem executá-lo e aponta formas que muitas vezes são uma falha, como uma consulta feita juntando textos.

**Forma**

```bash
bandit -r folder
```

**Exemplo**

```bash
bandit -q -r app
```

**Cuidado:** O silêncio não é uma prova. Ele não sabe quem pode ver um pedido, então não consegue achar uma permissão que falta nem uma regra de negócio quebrada.

**Aprenda:** [Ferramentas que leem código](../../modules/m08/tools-that-read-code/README.pt-BR.md) · [Documentação](https://bandit.readthedocs.io/en/latest/man/bandit.html)

## nosec

Diz ao Bandit que uma pessoa olhou um aviso desta linha e decidiu que ela é segura.

**Forma**

```python
statement = "..."  # nosec B608
```

**Exemplo**

```python
query = f"SELECT * FROM orders WHERE {self.rule} AND item LIKE :text ESCAPE '\\' ORDER BY {SORTS[sort]}"  # nosec B608
```

**Cuidado:** Sem o código da regra, ele esconde todo aviso da linha, também os de amanhã. Escreva o motivo por perto: aqui, nenhum texto juntado vem de um visitante.

**Aprenda:** [Ferramentas que leem código](../../modules/m08/tools-that-read-code/README.pt-BR.md) · [Documentação](https://bandit.readthedocs.io/en/latest/config.html)

## pip-audit

Compara as versões dos seus pacotes com uma lista pública de falhas conhecidas.

**Forma**

```bash
pip-audit -r requirements.txt
```

**Exemplo**

```bash
pip-audit --require-hashes --disable-pip -r requirements/runtime.txt
```

**Cuidado:** A resposta muda com o dia, mesmo quando o seu código é igual, então anote a data e rode de novo. Ele não diz se o seu código alcança a falha, e não acha um pacote malicioso.

**Aprenda:** [Pacotes de que você depende](../../modules/m08/packages-you-depend-on/README.pt-BR.md) · [Documentação](https://pypi.org/project/pip-audit/)

## pip install --require-hashes

Instala só arquivos cujo conteúdo tem o hash escrito no arquivo de trava, para um arquivo alterado ser recusado.

**Forma**

```text
package==version --hash=sha256:fingerprint of the file
```

**Exemplo**

```bash
python -m pip install --require-hashes -r requirements/dev.txt
```

**Cuidado:** O hash diz que o arquivo é o que você travou, e não que ele é bom. Todo pacote da lista precisa de uma versão e de um hash, inclusive os que os outros trazem.

**Aprenda:** [Preparar o ambiente](../../modules/m00/preparing-the-environment/README.pt-BR.md) · [Documentação](https://pip.pypa.io/en/stable/topics/secure-installs/)

## cyclonedx-py

Escreve a lista dos pacotes de uma versão, chamada SBOM, para você responder depois se uma falha nova a afeta.

**Forma**

```bash
cyclonedx-py requirements requirements.txt -o sbom.json
```

**Exemplo**

```bash
cyclonedx-py requirements requirements/runtime.txt --output-reproducible -o sbom.json
```

**Cuidado:** A lista diz que um pacote está lá, e não que o seu código usa a parte ruim dele. Guarde uma lista para cada versão publicada, e compare versões como números: `0.10` é mais nova que `0.9`.

**Aprenda:** [Uma lista de componentes](../../modules/m08/a-list-of-components/README.pt-BR.md) · [Documentação](https://cyclonedx-bom-tool.readthedocs.io/en/latest/usage.html)

## git log -S

Acha os commits que acrescentaram ou tiraram um texto, para um segredo apagado do código ainda ser achado no histórico.

**Forma**

```bash
git log --all --oneline -S text
```

**Exemplo**

```bash
git grep -n practice-only
git log --all --oneline -S practice-only
```

**Cuidado:** Sem `--all`, um branch que ninguém juntou não aparece. Troque o segredo primeiro, e só depois pense no histórico: as cópias já estão fora.

**Aprenda:** [Um segredo no histórico](../../modules/m06/a-secret-in-the-history/README.pt-BR.md) · [Documentação](https://git-scm.com/docs/gitdiffcore)

## Blocking and Informative Checks

Separa as verificações que param uma mudança das que só avisam. Uma verificação bloqueia quando o resultado dela depende só da mudança.

**Forma**

```text
blocks:  tests, code scanner
informs: known flaws in packages, because the list changes by itself
```

**Exemplo**

```text
permissions:
  contents: read
steps:
  - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
  - run: python -m pytest -q
  - run: bandit -q -r app
```

**Cuidado:** Uma verificação que falha sem motivo ensina as pessoas a ignorá-la. Uma informativa precisa de alguém responsável por lê-la. Fixe cada action pelo commit completo.

**Aprenda:** [Verificações de segurança no pipeline](../../modules/m08/security-checks-in-the-pipeline/README.pt-BR.md) · [Documentação](https://docs.github.com/en/actions/reference/security/secure-use)

---

[Guia](../../docs/localized/README.pt-BR.md) · [Referência](../README.pt-BR.md) · [Anterior: Arquivos e requisições externas](../files-and-outgoing-requests/README.pt-BR.md) · [Próxima: Logs e incidentes](../logs-and-incidents/README.pt-BR.md)

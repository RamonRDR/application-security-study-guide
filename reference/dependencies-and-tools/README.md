# Dependencies and Tools

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

The commands that look for flaws in the code, in the packages and in the history, and what each one cannot see.

## Security Regression Test

A test that sends the attack and passes only when the portal refuses it. The flaw cannot come back without someone noticing.

**Form**

```python
def test_the_attack_is_refused(client):
    answer = client.get("/the/attack")
    assert answer.status_code == expected
    assert "the protected text" not in answer.text
```

**Example**

```bash
python -m pytest -q
```

**Caution:** See it fail before the fix. A test that was never red may be checking nothing, or be refused for another reason.

**Learn:** [Your First Security Test](../../modules/m00/your-first-security-test/README.md) · [Documentation](https://docs.pytest.org/en/stable/how-to/assert.html)

## bandit

Reads Python code without running it and points to shapes that are often a flaw, such as a query made by joining texts.

**Form**

```bash
bandit -r folder
```

**Example**

```bash
bandit -q -r app
```

**Caution:** Silence is not a proof. It does not know who may see an order, so it cannot find a missing permission or a broken business rule.

**Learn:** [Tools That Read Code](../../modules/m08/tools-that-read-code/README.md) · [Documentation](https://bandit.readthedocs.io/en/latest/man/bandit.html)

## nosec

Tells Bandit that a person looked at one warning on this line and decided that it is safe.

**Form**

```python
statement = "..."  # nosec B608
```

**Example**

```python
query = f"SELECT * FROM orders WHERE {self.rule} AND item LIKE :text ESCAPE '\\' ORDER BY {SORTS[sort]}"  # nosec B608
```

**Caution:** Without the code of the rule it hides every warning of the line, also the ones of tomorrow. Write the reason near it: here, no joined text comes from a visitor.

**Learn:** [Tools That Read Code](../../modules/m08/tools-that-read-code/README.md) · [Documentation](https://bandit.readthedocs.io/en/latest/config.html)

## pip-audit

Compares the versions of your packages with a public list of known flaws.

**Form**

```bash
pip-audit -r requirements.txt
```

**Example**

```bash
pip-audit --require-hashes --disable-pip -r requirements/runtime.txt
```

**Caution:** The answer changes with the day, also when your code is the same, so write the date and run it again. It does not say if your code reaches the flaw, and it does not find a malicious package.

**Learn:** [Packages You Depend On](../../modules/m08/packages-you-depend-on/README.md) · [Documentation](https://pypi.org/project/pip-audit/)

## pip install --require-hashes

Installs only files whose content has the hash written in the lock file, so that a changed file is refused.

**Form**

```text
package==version --hash=sha256:fingerprint of the file
```

**Example**

```bash
python -m pip install --require-hashes -r requirements/dev.txt
```

**Caution:** The hash says that the file is the one that you locked, and not that it is good. Every package of the list needs a version and a hash, including the ones that the others bring.

**Learn:** [Preparing the Environment](../../modules/m00/preparing-the-environment/README.md) · [Documentation](https://pip.pypa.io/en/stable/topics/secure-installs/)

## cyclonedx-py

Writes the list of the packages of a version, called SBOM, so that you can answer later if a new flaw affects it.

**Form**

```bash
cyclonedx-py requirements requirements.txt -o sbom.json
```

**Example**

```bash
cyclonedx-py requirements requirements/runtime.txt --output-reproducible -o sbom.json
```

**Caution:** The list says that a package is there, and not that your code uses its bad part. Keep one list for each published version, and compare versions as numbers: `0.10` is newer than `0.9`.

**Learn:** [A List of Components](../../modules/m08/a-list-of-components/README.md) · [Documentation](https://cyclonedx-bom-tool.readthedocs.io/en/latest/usage.html)

## git log -S

Finds the commits that added or removed a text, so that a secret deleted from the code is still found in the history.

**Form**

```bash
git log --all --oneline -S text
```

**Example**

```bash
git grep -n practice-only
git log --all --oneline -S practice-only
```

**Caution:** Without `--all`, a branch that nobody merged does not appear. Change the secret first, and only then think about the history: the copies are already outside.

**Learn:** [A Secret in the History](../../modules/m06/a-secret-in-the-history/README.md) · [Documentation](https://git-scm.com/docs/gitdiffcore)

## Blocking and Informative Checks

Separates the checks that stop a change from the ones that only warn. A check blocks when its result depends only on the change.

**Form**

```text
blocks:  tests, code scanner
informs: known flaws in packages, because the list changes by itself
```

**Example**

```text
permissions:
  contents: read
steps:
  - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
  - run: python -m pytest -q
  - run: bandit -q -r app
```

**Caution:** A check that fails without a reason teaches people to ignore it. An informative one needs an owner who reads it. Pin each action by its full commit.

**Learn:** [Security Checks in the Pipeline](../../modules/m08/security-checks-in-the-pipeline/README.md) · [Documentation](https://docs.github.com/en/actions/reference/security/secure-use)

---

[Guide](../../README.md) · [Reference](../README.md) · [Previous: Files and Outgoing Requests](../files-and-outgoing-requests/README.md) · [Next: Logs and Incidents](../logs-and-incidents/README.md)

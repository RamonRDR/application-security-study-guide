# Dependencias y herramientas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Los comandos que buscan fallos en el código, en los paquetes y en el historial, y lo que cada uno no puede ver.

## Security Regression Test

Una prueba que envía el ataque y pasa solo cuando el portal lo rechaza. El fallo no puede volver sin que alguien lo note.

**Forma**

```python
def test_the_attack_is_refused(client):
    answer = client.get("/the/attack")
    assert answer.status_code == expected
    assert "the protected text" not in answer.text
```

**Ejemplo**

```bash
python -m pytest -q
```

**Cuidado:** Mírala fallar antes de la corrección. Una prueba que nunca estuvo en rojo puede no comprobar nada, o ser rechazada por otro motivo.

**Aprende:** [Tu primera prueba de seguridad](../../modules/m00/your-first-security-test/README.es.md) · [Documentación](https://docs.pytest.org/en/stable/how-to/assert.html)

## bandit

Lee código Python sin ejecutarlo y señala formas que muchas veces son un fallo, como una consulta hecha uniendo textos.

**Forma**

```bash
bandit -r folder
```

**Ejemplo**

```bash
bandit -q -r app
```

**Cuidado:** El silencio no es una demostración. No sabe quién puede ver un pedido, así que no puede encontrar un permiso que falta ni una regla de negocio rota.

**Aprende:** [Herramientas que leen código](../../modules/m08/tools-that-read-code/README.es.md) · [Documentación](https://bandit.readthedocs.io/en/latest/man/bandit.html)

## nosec

Le dice a Bandit que una persona miró un aviso de esta línea y decidió que es segura.

**Forma**

```python
statement = "..."  # nosec B608
```

**Ejemplo**

```python
query = f"SELECT * FROM orders WHERE {self.rule} AND item LIKE :text ESCAPE '\\' ORDER BY {SORTS[sort]}"  # nosec B608
```

**Cuidado:** Sin el código de la regla, oculta todos los avisos de la línea, también los de mañana. Escribe el motivo cerca: aquí, ningún texto unido viene de un visitante.

**Aprende:** [Herramientas que leen código](../../modules/m08/tools-that-read-code/README.es.md) · [Documentación](https://bandit.readthedocs.io/en/latest/config.html)

## pip-audit

Compara las versiones de tus paquetes con una lista pública de fallos conocidos.

**Forma**

```bash
pip-audit -r requirements.txt
```

**Ejemplo**

```bash
pip-audit --require-hashes --disable-pip -r requirements/runtime.txt
```

**Cuidado:** La respuesta cambia con el día, aunque tu código sea igual, así que anota la fecha y ejecútalo otra vez. No dice si tu código alcanza el fallo, y no encuentra un paquete malicioso.

**Aprende:** [Paquetes de los que dependes](../../modules/m08/packages-you-depend-on/README.es.md) · [Documentación](https://pypi.org/project/pip-audit/)

## pip install --require-hashes

Instala solo archivos cuyo contenido tiene el hash escrito en el archivo de bloqueo, para que un archivo alterado sea rechazado.

**Forma**

```text
package==version --hash=sha256:fingerprint of the file
```

**Ejemplo**

```bash
python -m pip install --require-hashes -r requirements/dev.txt
```

**Cuidado:** El hash dice que el archivo es el que bloqueaste, y no que sea bueno. Cada paquete de la lista necesita una versión y un hash, también los que traen los otros.

**Aprende:** [Preparar el entorno](../../modules/m00/preparing-the-environment/README.es.md) · [Documentación](https://pip.pypa.io/en/stable/topics/secure-installs/)

## cyclonedx-py

Escribe la lista de los paquetes de una versión, llamada SBOM, para que puedas responder después si un fallo nuevo la afecta.

**Forma**

```bash
cyclonedx-py requirements requirements.txt -o sbom.json
```

**Ejemplo**

```bash
cyclonedx-py requirements requirements/runtime.txt --output-reproducible -o sbom.json
```

**Cuidado:** La lista dice que un paquete está ahí, y no que tu código usa su parte mala. Guarda una lista por cada versión publicada, y compara versiones como números: `0.10` es más nueva que `0.9`.

**Aprende:** [Una lista de componentes](../../modules/m08/a-list-of-components/README.es.md) · [Documentación](https://cyclonedx-bom-tool.readthedocs.io/en/latest/usage.html)

## git log -S

Encuentra los commits que agregaron o quitaron un texto, para que un secreto borrado del código todavía se encuentre en el historial.

**Forma**

```bash
git log --all --oneline -S text
```

**Ejemplo**

```bash
git grep -n practice-only
git log --all --oneline -S practice-only
```

**Cuidado:** Sin `--all`, una rama que nadie unió no aparece. Cambia el secreto primero, y solo después piensa en el historial: las copias ya están afuera.

**Aprende:** [Un secreto en el historial](../../modules/m06/a-secret-in-the-history/README.es.md) · [Documentación](https://git-scm.com/docs/gitdiffcore)

## Blocking and Informative Checks

Separa las comprobaciones que detienen un cambio de las que solo avisan. Una comprobación bloquea cuando su resultado depende solo del cambio.

**Forma**

```text
blocks:  tests, code scanner
informs: known flaws in packages, because the list changes by itself
```

**Ejemplo**

```text
permissions:
  contents: read
steps:
  - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
  - run: python -m pytest -q
  - run: bandit -q -r app
```

**Cuidado:** Una comprobación que falla sin motivo le enseña a la gente a ignorarla. Una informativa necesita a alguien responsable de leerla. Fija cada action por su commit completo.

**Aprende:** [Comprobaciones de seguridad en el pipeline](../../modules/m08/security-checks-in-the-pipeline/README.es.md) · [Documentación](https://docs.github.com/en/actions/reference/security/secure-use)

---

[Guía](../../docs/localized/README.es.md) · [Referencia](../README.es.md) · [Anterior: Archivos y peticiones externas](../files-and-outgoing-requests/README.es.md) · [Siguiente: Logs e incidentes](../logs-and-incidents/README.es.md)

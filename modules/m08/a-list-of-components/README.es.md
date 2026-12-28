# Una lista de componentes

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Generar un SBOM y usarlo para responder si un fallo nuevo te afecta

## Prerrequisitos

[Paquetes de los que dependes](../packages-you-depend-on/README.es.md), con `.venv-tools` y el archivo `old-versions.txt`.

## Conceptos

Viernes, 17:00. Las noticias hablan de un fallo en un paquete que "todo el mundo usa", y la dirección de Nortefrio pregunta: "¿Nos afecta?" Con un portal, abres un archivo. Con diez sistemas, y tres versiones de cada uno todavía en uso en algún lugar, pasas la noche buscando. La pregunta debería tomar un minuto.

Un SBOM, una lista de materiales de software, es una lista de los componentes de una versión de un programa: nombre, versión, hashes y un identificador, en un formato que leen los programas. Usamos [CycloneDX](https://cyclonedx.org/) en JSON. Genera la lista cuando publiques una versión y guárdala junto con esa versión. Una lista hecha hoy a partir de la rama principal no dice nada sobre la versión que un cliente instaló en marzo.

La lista responde "¿lo tenemos?". No responde:

- **¿Puede un atacante llegar a él?** Ese es el trabajo de la lección anterior. Cuando sabes la respuesta, un documento [VEX](https://cyclonedx.org/capabilities/vex/) les dice a tus clientes, en el mismo tipo de formato, si el fallo se puede explotar en tu producto.
- **¿Qué está fuera de la lista?** Tiene lo que la herramienta pudo ver. La nuestra se hace a partir de `runtime.txt`, así que no tiene Python, SQLite ni el sistema operativo.

## Ejemplos

Genera dos listas: una de tu portal y otra que hace el papel de una versión vieja todavía en uso:

```bash
.venv-tools/bin/cyclonedx-py requirements requirements/runtime.txt --output-reproducible -o sbom-1.0.json
.venv-tools/bin/cyclonedx-py requirements old-versions.txt --output-reproducible -o sbom-old.json
```

Con `--output-reproducible`, la misma entrada da el mismo archivo, así que una diferencia entre dos listas es una diferencia real. Abre `sbom-1.0.json` y busca `jinja2`. Este es un componente (acortado):

```json
{
  "name": "jinja2",
  "purl": "pkg:pypi/jinja2@3.1.6",
  "type": "library",
  "version": "3.1.6"
}
```

Una persona no lee este archivo, lo lee un programa. Lee `practice/m08/a-list-of-components/affected.py`. Su función más importante compara las versiones como números:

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

Ahora pregunta a las dos listas por el fallo de Jinja2, corregido en 3.1.6:

```bash
python ../application-security-study-guide/practice/m08/a-list-of-components/affected.py jinja2 3.1.6 sbom-1.0.json sbom-old.json
```

## Resultados esperados

```text
sbom-1.0.json: jinja2 3.1.6, not older than 3.1.6
sbom-old.json: jinja2 3.1.5, OLDER than 3.1.6
```

Tienes la respuesta para cada versión en un segundo: el portal de hoy no tiene el fallo, y la versión vieja sí. El portal tiene 17 componentes, y `runtime.in` pide solo algunos de ellos. Los demás vinieron con esos, y cuentan de la misma manera.

## Errores comunes

Comparar las versiones como textos. Generar la lista una vez y nunca más. Guardar solo la más nueva, cuando versiones viejas siguen en uso. Leer "is not in the list" como "no nos afecta": el nombre puede estar escrito de otra manera, o el componente puede estar fuera de lo que ve la herramienta. Responder "nos afecta" solo porque el paquete está ahí, antes de mirar el alcance.

## Seguridad

La lista también ayuda a un atacante que quiere saber qué paquetes viejos tienes. Entrégala a los clientes que la necesitan y no la sirvas en una página del portal. Ocultarla tampoco es una defensa: actualiza los paquetes.

## Actividad guiada

1. Hoy alguien publica tres fallos inventados: en `starlette` antes de 1.11.10, en `typing_extensions` antes de 4.9 y en `h11` antes de 0.16.0. Para cada uno, predice si tu portal está afectado y después pregunta al programa. ¿En cuál daría la respuesta equivocada una comparación de textos?
2. Alguien publica un fallo en SQLite. Pregunta al programa por `sqlite`. ¿Qué quiere decir su respuesta, y cómo averiguas la versión que usa el portal?
3. Escribe la respuesta para la dirección sobre el fallo de Jinja2, en cuatro frases como máximo, para alguien que no programa.

Compara con la [respuesta](../answers/README.es.md#una-lista-de-componentes).

## Resumen

Un SBOM es la lista de componentes de una versión publicada. Guarda una para cada versión y deja que un programa compare los números. La lista dice lo que tienes. El alcance, y lo que la herramienta no pudo ver, todavía necesitan una persona.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Paquetes de los que dependes](../packages-you-depend-on/README.es.md) · [Siguiente: Comprobaciones de seguridad en el pipeline](../security-checks-in-the-pipeline/README.es.md)

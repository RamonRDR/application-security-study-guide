# Herramientas que leen código

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Ejecutar un analizador de código y separar lo que encuentra de lo que no ve

## Prerrequisitos

[Fallar de forma segura](../../m07/failing-safely/README.es.md) y tu carpeta `my-stockgate`, con las correcciones de M07.

## Conceptos

Encontraste los fallos del portal leyendo, atacando y probando. ¿Puede hacerlo un programa? Un analizador de código lee los archivos sin ejecutarlos y compara cada línea con una lista de formas malas conocidas: una consulta hecha uniendo textos, una contraseña escrita en el código, un comando que pasa por el shell. Es rápido, nunca se cansa y lee el archivo que nadie abrió durante un año.

Conoce la forma del código, y no para qué sirve. Esto da dos tipos de error:

- **Falsa alarma.** La línea tiene la forma mala y aquí es segura. Cada una cuesta el tiempo de una persona, y muchas le enseñan al equipo a dejar de leer.
- **Silencio.** El fallo está ahí y no tiene una forma mala. "Un proveedor no puede abrir el pedido de otra empresa" es una regla de Nortefrio. Ninguna lista de líneas malas la contiene.

Así que "ningún problema" quiere decir "ninguna de las formas que conozco", y nunca "seguro". Usamos [Bandit](https://bandit.readthedocs.io/en/latest/), un analizador para Python.

## Ejemplos

Las herramientas de este módulo traen muchos paquetes, y el portal no los necesita. Dales un entorno propio. En `my-stockgate`:

```bash
cp ../application-security-study-guide/stockgate/requirements/tools.txt requirements/
python -m venv .venv-tools
.venv-tools/bin/python -m pip install --require-hashes -r requirements/tools.txt
```

En PowerShell, solo cambia la última línea. En todos los comandos de este módulo, escribe `Scripts` donde lees `bin`:

```powershell
.venv-tools/Scripts/python -m pip install --require-hashes -r requirements/tools.txt
```

Antes de mirar tu copia, mide la herramienta. El prototipo `0.1` tiene 22 fallos, y `flaws.json` los lista todos. ¿Cuántos encontrará Bandit? Escribe tu número y ejecuta:

```bash
.venv-tools/bin/bandit -q -r ../application-security-study-guide/stockgate/0.1/app
.venv-tools/bin/bandit -q -r app
```

## Resultados esperados

En el prototipo, dos avisos (acortados):

```text
>> Issue: [B608:hardcoded_sql_expressions] Possible SQL injection vector through string-based query construction.
   Severity: Medium   Confidence: Low
   Location: ../application-security-study-guide/stockgate/0.1/app/orders.py:33:14
>> Issue: [B608:hardcoded_sql_expressions] Possible SQL injection vector through string-based query construction.
   Severity: Medium   Confidence: Medium
   Location: ../application-security-study-guide/stockgate/0.1/app/people.py:26:25
```

El primero es `sql-in-the-search`, encontrado con confianza "baja". El segundo apunta a la línea de `role-changed-by-the-profile`, por otro motivo: ve textos unidos en SQL, pero los nombres de las columnas vienen del código. El fallo real, que un proveedor puede escribir la columna `role`, no está en el mensaje. La cuenta honesta es un fallo encontrado, una línea que merecía una mirada y silencio sobre los otros 20.

Tu propia copia tiene cuatro avisos, todos B608, en `app/store.py`. Los decides en la actividad. Los comandos de este módulo se ejecutaron en Linux.

## Errores comunes

Escribir `nosec` solo: calla todas las reglas en esa línea, así que escribe siempre el código de la regla. Creer que una línea callada sigue siendo segura: `nosec` también calla el próximo error ahí. Cambiar código bueno solo para complacer a la herramienta. Leer "nosec encountered, but no failed test" como un hallazgo: Bandit mira la línea por partes y dice que algunas no tenían nada que callar. Ejecutarlo en las pruebas, donde cada `assert` da un aviso.

## Seguridad

El informe de un analizador es un mapa de fallos posibles, con archivo y línea. No lo publiques, y no envíes el código de tu empresa a un analizador en línea sin permiso.

## Actividad guiada

1. Para cada uno de los cuatro avisos, averigua de dónde viene cada texto unido. ¿Puede un visitante elegir alguna parte? Cuando la respuesta sea no, pon `# nosec B608` al final de la línea que muestra el aviso y escribe el motivo en la docstring de `app/store.py`. Ejecuta Bandit de nuevo.
2. La clave de `key-in-the-code` era un texto fijo, y Bandit no dijo nada. Crea `try_names.py` con las dos líneas de abajo, predice cuál da un aviso, ejecuta Bandit sobre él y bórralo.
3. En una copia de `store.py`, pon el texto del visitante directamente en la consulta de `search`, en la línea que ahora tiene `nosec`: `LIKE '%{text}%'` en lugar de `LIKE :text`. Ejecuta Bandit sobre la copia. ¿Qué concluyes, y qué te protege?

```python
FEED_KEY = "practice-feed-key"
feed_token = "practice-feed-key"
```

Compara con la [respuesta](../answers/README.es.md#herramientas-que-leen-código).

## Resumen

Un analizador conoce formas malas de código, y no las reglas de tu negocio. Mídelo en un código cuyos fallos conoces. Decide cada aviso y, cuando calles uno, escribe el motivo y el código de la regla. Su silencio no es una prueba, así que las pruebas y la revisión siguen.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Siguiente: Paquetes de los que dependes](../packages-you-depend-on/README.es.md)

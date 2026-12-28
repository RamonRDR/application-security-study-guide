# Plantillas que vienen de usuarios

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Permitir que una persona personalice un texto sin que el texto se ejecute

## Prerrequisitos

[Ejecutar comandos del sistema](../running-system-commands/README.es.md). Vuelve a la carpeta `my-stockgate`.

## Conceptos

Una persona puede escribir un saludo en el perfil, y `{{ company }}` en él se convierte en el nombre de la empresa. El portal lo hace entregando el texto a Jinja2, el mismo motor que arma las páginas.

Un lenguaje de plantillas es un pequeño lenguaje de programación. Calcula, repite y lee atributos de objetos. Quien escribe una plantilla escribe un programa que se ejecuta en tu servidor. La función necesitaba un nombre, y el portal dio un lenguaje entero.

Separa dos cosas:

- **Un valor dentro de tu plantilla** es normal y seguro: tú escribiste la plantilla, y la persona llena un espacio.
- **El texto de una persona como plantilla**, en `from_string(text)`, es una inyección.

El portal usa el sandbox de Jinja2, que bloquea los atributos más peligrosos. En esta guía solo protege tu equipo durante la práctica. La plantilla todavía se ejecuta, todavía puede gastar mucha memoria, y [la documentación de Jinja2](https://jinja.palletsprojects.com/en/stable/sandbox/) dice que el sandbox por sí solo no es seguridad perfecta.

## Ejemplos

Con el portal en marcha, guarda el saludo `{{ 111 * 111 }}` en el perfil de Ana. Después escribe la regla como una prueba:

```python
def test_the_greeting_does_not_run(log_in):
    page = log_in("ana").post("/profile", data={"greeting": "{{ 111 * 111 }} for {{ company }}"}).text
    assert "{{ 111 * 111 }} for Serra Azul" in page
    assert "12321" not in page
```

La corrección hace solo lo que la función prometía. En `app/people.py`, borra el import de `SandboxedEnvironment` y agrega, encima de `profile`:

```python
def read_greeting(text: str, company: str) -> str:
    """The only thing that a greeting can do is to show the company."""
    return text.replace("{{ company }}", company)
```

En `profile`, esta línea ocupa el lugar de los comentarios y del sandbox:

```python
    greeting = read_greeting(person["greeting"], person["company"])
```

## Resultados esperados

Antes de la corrección, el perfil muestra `12321`: el servidor hizo la cuenta. Después de ella, la página muestra el texto `{{ 111 * 111 }}`, y `Hello, Serra Azul!` sigue funcionando:

```bash
python ../application-security-study-guide/practice/check.py greeting-runs-as-a-template
```

```text
1 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

La corrección también eliminó un defecto: un saludo con un error, como `{{ 1`, hacía que el perfil respondiera 500 siempre. El costo es una forma más estricta. `{{company}}`, sin espacios, funcionaba antes y ahora queda como texto. En un sistema real, mira los saludos guardados antes de cambiar esto.

## Errores comunes

Rechazar `{{`: Jinja2 también tiene `{% %}`, y el verificador lo usa. Usar `text.format(person=person)`: el format de Python también lee atributos, así que `{person.__class__}` se sale de la lista de nombres. Unir el texto de una persona a tu plantilla con una f-string antes de renderizar: es la misma inyección, una línea antes.

## Seguridad

La multiplicación demuestra que el texto se ejecuta. Detente ahí. Buscar una salida del sandbox no enseña nada sobre la corrección, que es no ejecutar el texto.

## Actividad guiada

Los proveedores piden un segundo nombre, `{{ phone }}`. El script `practice/m02/templates-from-users/greeting.py` tiene dos formas de llenar una lista de nombres:

```python
def fill_in_turns(text, values):
    for name, value in values.items():
        text = text.replace("{{ " + name + " }}", value)
    return text


def fill_once(text, values):
    return NAME.sub(lambda found: values.get(found[1], found[0]), text)
```

1. Una empresa se registró con el nombre `{{ phone }} Ltd`. Predice qué muestra `Hello, {{ company }}!` en cada versión. Ejecuta el script y compara.
2. ¿Qué regla de este módulo rompe la primera versión?
3. Un colega prefiere `string.Template` de Python, con `$company`. Nombra una ventaja y un límite. Pruébalo con el texto `Hello, $company! It costs $5`.

Compara con la [respuesta](../answers/README.es.md#plantillas-que-vienen-de-usuarios). El portal solo necesita la empresa, así que no lo cambies.

## Resumen

El texto de una persona nunca es la plantilla. Da la menor función que resuelve la necesidad: un nombre para reemplazar, o una lista pequeña de nombres que se llena en una sola lectura. Un sandbox limita el daño y no quita la causa.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Ejecutar comandos del sistema](../running-system-commands/README.es.md) · [Siguiente: Deserialización insegura](../unsafe-deserialization/README.es.md)

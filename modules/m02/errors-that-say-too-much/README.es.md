# Errores que hablan de más

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Dar al visitante un error corto y guardar los detalles donde el equipo los encuentre

## Prerrequisitos

[Expresiones regulares lentas](../slow-regular-expressions/README.es.md) y las correcciones de las lecciones anteriores en `my-stockgate`.

## Conceptos

Cuando el código se rompe, dos personas necesitan saberlo, y necesitan cosas distintas. El visitante necesita saber que no funcionó y qué hacer. El equipo necesita la línea exacta, el mensaje y la hora. El portal le da todo al visitante: nombres de archivos, código, los paquetes usados y a veces un trozo de datos. Para un atacante, eso es un mapa gratis. También es así como se encuentran muchas inyecciones, porque la página muestra la consulta que se rompió.

La corrección tiene dos mitades:

- **Para el visitante:** una frase corta y una referencia aleatoria.
- **Para el equipo:** los detalles en el log, con la misma referencia. El visitante dice la referencia, y el equipo encuentra la línea.

Esto vale solo para los errores que nadie esperaba. Una respuesta como "The price was already approved" se escribió para el visitante y se queda. Para un solo formato de error en una API, mira [el contrato de errores](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m04/error-contract/README.es.md), que es opcional.

El log también es un texto con lectores, así que la forma de este módulo vuelve. Si un valor del visitante tiene un salto de línea, puede escribir una línea falsa. Con `%r`, Python muestra el salto como `\n`, y el registro queda en una línea.

## Ejemplos

Necesitas un error que siempre exista. Una prueba puede agregar una ruta que se rompe a su propia copia del portal:

```python
def test_an_error_keeps_its_details_in_the_log(portal, visitor, caplog):
    @portal.get("/broken")
    def broken():
        raise RuntimeError("the password of the database is wrong")

    answer = visitor.get("/broken")
    assert answer.status_code == 500
    assert "password" not in answer.text and "Traceback" not in answer.text
    assert "the password of the database is wrong" in caplog.text
```

En `app/main.py`, cambia `import traceback` por `import logging` e `import secrets`. Debajo de `LOCAL_NAMES`, agrega:

```python
log = logging.getLogger("stockgate")
```

Y cambia lo que ocurre después de `except Exception:`, incluido el comentario del fallo:

```python
            # The visitor receives a reference, and the log keeps the details under it.
            reference = secrets.token_hex(4)
            log.exception("error %s in %s %r", reference, request.method, request.url.path)
            return PlainTextResponse(f"Something went wrong. Reference: {reference}", 500)
```

## Resultados esperados

Antes de la corrección, la prueba falla porque la página tiene el mensaje de la contraseña. Después de ella, la prueba pasa. Este es un error real del portal, un documento cuyo nombre tiene 300 letras. El visitante recibe:

```text
Something went wrong. Reference: 7e931330
```

Y la terminal del portal muestra, resumido y en Linux:

```text
error 7e931330 in POST '/orders/1/documents'
Traceback (most recent call last):
  ...
  File "/tmp/m02/my-stockgate/app/orders.py", line 81, in add_document
OSError: [Errno 36] File name too long: '/tmp/m02/my-stockgate/data/documents/1/aaaa...
```

La última línea tiene la carpeta del servidor y el nombre elegido por el visitante. Ambos son útiles para el equipo, y ninguno debería estar en la página.

## Errores comunes

Mostrar solo `str(error)`: esa última línea es exactamente el mensaje del error. Ocultar el error y no registrarlo: el atacante no aprende nada, y tú tampoco. Responder 200 con "algo salió mal": los programas que te llaman creen que funcionó. Usar un número creciente como referencia: cuenta cuántos errores tuviste.

## Seguridad

El log es una copia de tus datos que lee más gente y que dura más. Nunca escribas en él contraseñas, cookies de sesión, códigos de restablecimiento, claves ni el cuerpo entero de una petición. OWASP mantiene [una lista de lo que se debe dejar fuera](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html). Una excepción también puede llevar un trozo de datos en su mensaje, así que el acceso al log también debe limitarse.

## Actividad guiada

1. Lee el ataque `error-with-details` en `stockgate/attacks.py`. ¿Qué tres formas de causar un error prueba? ¿Cuáles cerró la segunda lección?
2. Un colega dice: "limita el nombre del documento y el fallo queda corregido". Explica por qué esa no es la causa.
3. Predice las dos salidas y después ejecuta en `python`:

```python
name = "ana\nERROR payment of order 3 refused"
print("ERROR wrong password for %s" % name)
print("ERROR wrong password for %r" % name)
```

4. Ejecuta todas las pruebas y el verificador con `M02`. Después compara tu carpeta `app` con `stockgate/0.2/app`.

Compara con la [respuesta](../answers/README.es.md#errores-que-hablan-de-más).

## Resumen

El visitante recibe una frase corta y una referencia. El equipo encuentra los detalles en el log, con la misma referencia. Un solo lugar trata todo error inesperado, y el log no tiene secretos ni líneas escritas por un visitante.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Expresiones regulares lentas](../slow-regular-expressions/README.es.md)

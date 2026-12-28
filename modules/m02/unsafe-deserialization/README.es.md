# Deserialización insegura

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Sustituir un formato que puede ejecutar código por uno que solo lleva datos

## Prerrequisitos

[Plantillas que vienen de usuarios](../templates-from-users/README.es.md). Esta lección usa un script pequeño y no cambia el portal.

## Conceptos

Para guardar un objeto en un archivo, una cookie o una cola, un programa lo convierte en bytes. Eso es **serialización**. Leer los bytes y armar el objeto otra vez es **deserialización**, y aquí está la pregunta: ¿qué pueden pedir los bytes?

- **JSON** puede describir textos, números, booleanos, `null`, listas y objetos. No existe una forma de escribir "llama a esta función" en él.
- **pickle**, de Python, puede guardar casi cualquier objeto. Para eso, sus bytes son instrucciones, y una de ellas llama a una función. [Su documentación](https://docs.python.org/3/library/pickle.html) advierte que unos datos hechos a propósito ejecutan código durante la lectura.

Así que `pickle.loads` es un intérprete, y la forma es la que ya conoces. Otros formatos tienen el mismo problema con otros nombres. En YAML, el paquete PyYAML tiene `yaml.load`, cuyo peligro depende del loader que eliges, y [`yaml.safe_load`](https://pyyaml.org/wiki/PyYAMLDocumentation), que acepta solo datos simples.

## Ejemplos

Imagina que el portal permite exportar una búsqueda a un archivo e importarla después. El script `practice/m02/unsafe-deserialization/saved_search.py` lo lee de dos formas. La primera comprueba el tipo después de leer:

```python
def read_with_pickle(content):
    saved = pickle.loads(content)
    if not isinstance(saved, dict):
        raise ValueError("not a search")
    return saved
```

Esta clase arma un archivo que pide una llamada a `print`:

```python
class Surprise:
    def __reduce__(self):
        return print, ("this ran while the file was being read",)
```

La segunda forma usa JSON y después comprueba la longitud, los campos y cada valor:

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

Observa el orden en el segundo caso. La frase aparece, y solo después la comprobación rechaza. El archivo fue rechazado, y su código ya se había ejecutado. `print` podría ser cualquier otra función, con los permisos del portal.

El cuarto caso muestra por qué JSON solo no basta. `price DESC` es un JSON perfecto y una opción equivocada. El formato quita el código, y la validación comprueba el contenido.

## Errores comunes

Comprobar después de `pickle.loads`: demasiado tarde, como viste. "El archivo viene de nuestra propia caché": entonces la pregunta es quién puede escribir en la caché. Firmar el pickle y aceptarlo de otros: la firma demuestra quién hizo el archivo, no que sea inofensivo. Quien tiene la clave, o la roba, ejecuta código en tu servidor. Firmar solo tiene sentido cuando tu sistema es el que escribe y lee, e incluso ahí JSON es un riesgo menor.

## Seguridad

La demostración muestra una frase y se detiene ahí. Nunca abras un pickle que recibiste o descargaste, ni "para ver qué tiene dentro": abrirlo es ejecutarlo. Los modelos de aprendizaje automático a veces también se comparten en este formato.

## Actividad guiada

1. Di si `read_with_json` acepta cada contenido y qué línea decide: `{"search": "tape", "sort": "price", "role": "staff"}`, `{"search": 7, "sort": "price"}`, `{"search": "' OR 1 = 1 --", "sort": "item"}` y `["tape", "price"]`.
2. El equipo también quiere guardar la fecha de la búsqueda. JSON no tiene fechas. Decide cómo escribirla y cómo comprobarla al leer.
3. Un servicio antiguo guardó 5000 búsquedas con pickle en su propio disco, y nadie más escribe ahí. Planea el cambio a JSON en tres pasos.

Compara con la [respuesta](../answers/README.es.md#deserialización-insegura).

## Resumen

Pregunta qué pueden pedir los bytes. pickle puede llamar funciones durante la lectura, así que ninguna comprobación posterior ayuda. Usa un formato que solo lleva datos y después valida el contenido como cualquier otra entrada.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Plantillas que vienen de usuarios](../templates-from-users/README.es.md) · [Siguiente: Expresiones regulares lentas](../slow-regular-expressions/README.es.md)

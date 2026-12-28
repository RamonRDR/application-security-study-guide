# Expresiones regulares lentas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Medir una expresión que una entrada corta puede bloquear y reescribirla

## Prerrequisitos

[Deserialización insegura](../unsafe-deserialization/README.es.md). Esta lección usa un script pequeño y no cambia el portal.

## Conceptos

Una expresión regular también puede ser el fallo. Esta, para un teléfono, parece razonable:

```text
([0-9]+[ -]?)+
```

Grupos de dígitos, cada uno con un separador opcional. El problema es que el separador es opcional. El texto `111` puede ser un grupo de tres, o `1` y `11`, u `11` y `1`, o tres grupos. Cuando el texto termina con un carácter equivocado, el motor de Python retrocede y prueba todas las divisiones antes de decir que no. Eso es el **backtracking**. Cada dígito nuevo duplica el número de divisiones.

Un texto corto puede entonces ocupar el procesador durante horas. El nombre de este ataque es ReDoS, una denegación de servicio por expresión regular. En el portal, `change_profile` es una función `async`, así que, mientras la expresión se ejecuta, ese proceso no responde a nadie más.

Busca una repetición dentro de otra, o dos repeticiones seguidas que aceptan los mismos caracteres. La pregunta es: "¿el mismo texto se puede dividir de más de una forma?".

## Ejemplos

El script `practice/m02/slow-regular-expressions/measure.py` compara esa expresión con esta:

```text
[0-9]+([ -][0-9]+)*[ -]?
```

Aquí el separador es obligatorio para empezar un grupo nuevo, así que solo hay una forma de dividir los dígitos. La entrada es una fila de dígitos seguida de `x`. El script va de 14 a 26 dígitos y se detiene en la primera entrada que tarda más de 0,2 segundos.

```bash
python ../application-security-study-guide/practice/m02/slow-regular-expressions/measure.py
```

## Resultados esperados

Una ejecución en Linux, con Python 3.12. Tus tiempos serán otros, y el crecimiento será parecido:

```text
slow ([0-9]+[ -]?)+
  14 digits:      0.940 ms
  16 digits:      3.930 ms
  18 digits:     15.712 ms
  20 digits:     59.509 ms
  22 digits:    240.446 ms
fast [0-9]+([ -][0-9]+)*[ -]?
  14 digits:      0.004 ms
  16 digits:      0.001 ms
  18 digits:      0.001 ms
  20 digits:      0.001 ms
  22 digits:      0.001 ms
  24 digits:      0.001 ms
  26 digits:      0.002 ms
```

Dos dígitos más cuestan cuatro veces más. A este ritmo, 40 dígitos tardarían unas 17 horas. Ese número es un cálculo, no una medición, y no debes intentar confirmarlo.

Las defensas, en orden:

1. **Limita la longitud antes de la expresión.** Es barato y ayuda con toda expresión, pero 22 dígitos ya eran demasiados para la lenta.
2. **Reescríbela** para que cada texto tenga una sola división.
3. **No uses una**, si el código queda más claro. Muchas veces `split` e `isdigit` bastan.

El `PHONE` del portal, `[0-9][0-9 -]{2,18}[0-9]`, tiene una sola repetición, con un máximo. Rechaza un texto largo rápidamente.

## Errores comunes

Probar solo teléfonos buenos: coinciden al primer intento, y la expresión lenta parece rápida. La entrada que hace daño es la que casi coincide. Esperar un límite de tiempo: el módulo `re` de Python no lo tiene. Copiar una expresión de una página porque tiene muchos votos: mídela con un carácter equivocado al final.

## Seguridad

Mantén las entradas cortas y auméntalas despacio, como hace el script. Si una medición se queda colgada, presiona Ctrl+C. Nunca envíes un texto así a un sistema que no es tuyo: detener un servicio es un daño, aunque sea "solo para probar".

## Actividad guiada

Tres expresiones, siempre usadas con `fullmatch`:

```text
A  ([0-9]+)*
B  [0-9 -]+
C  [0-9]+[0-9]+
```

1. Antes de medir, di para cada una si los mismos dígitos se pueden dividir de más de una forma.
2. Copia `measure.py` a tu carpeta y pon cada expresión en el lugar de `SLOW`. ¿Cuáles son lentas?
3. Solo para C, cambia `SIZES` a `(1000, 2000, 4000, 8000)`. ¿Qué ves ahora?
4. Reescribe A y C para que acepten los mismos textos con una sola división.

Compara con la [respuesta](../answers/README.es.md#expresiones-regulares-lentas).

## Resumen

Una expresión es lenta cuando el mismo texto se puede dividir de muchas formas y después no coincide. Mide con entradas crecientes que casi coinciden, limita la longitud antes y reescribe hasta que haya una sola división.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Deserialización insegura](../unsafe-deserialization/README.es.md) · [Siguiente: Errores que hablan de más](../errors-that-say-too-much/README.es.md)

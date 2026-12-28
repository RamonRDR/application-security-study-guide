# Archivos comprimidos

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Limitar el tamaño, la cantidad y las rutas de los archivos dentro de un comprimido

## Prerrequisitos

[Rutas que escapan](../paths-that-escape/README.es.md).

## Conceptos

Bruno quiere enviar veinte documentos en un ZIP. El portal lo rechaza, porque un ZIP no está en la lista de tipos. Es una decisión, y es buena mientras nadie necesite más. Esta lección muestra qué evita la decisión, y qué escribir el día en que la respuesta sea sí.

Un archivo comprimido es una lista de nombres, tamaños y contenidos, y el visitante escribió todo. Las comprobaciones de las dos últimas lecciones miran un archivo por fuera. Dentro, todo empieza de nuevo:

- **Tamaño.** Los ceros se comprimen unas mil veces. Un límite para lo que llega no dice nada sobre lo que sale.
- **Cantidad.** Muchos archivos diminutos también usan el disco y el tiempo.
- **Rutas.** Una entrada puede llamarse `../../outside.txt`.
- **Enlaces.** Una entrada puede ser un enlace a un archivo que no está en el comprimido.

La lista también tiene el tamaño de cada archivo. Rechaza primero por él, porque casi no cuesta. Pero quien envió escribió ese número, así que cuenta otra vez los bytes que salen de verdad, y detente a la mitad cuando pasen el límite.

## Ejemplos

Copia la carpeta de la lección, desde la carpeta que contiene `application-security-study-guide`:

```bash
cp -r application-security-study-guide/practice/m07/archives-and-their-contents my-archives
cd my-archives
python make_archives.py
```

Crea ocho comprimidos pequeños. Antes de abrirlos con un programa, lee `open_archives.py`. `check_list` mira lo que cada uno dice de sí mismo, y `read_all` cuenta lo que llega de verdad:

```python
def read_all(archive):
    """Read in small pieces and count the bytes that really arrive."""
    entries = [entry for entry in archive.infolist() if not entry.is_dir()]
    check_list(entries)
    found, total = {}, 0
    for entry in entries:
        content = b""
        with archive.open(entry) as file:
            while piece := file.read(65536):
                total += len(piece)
                content += piece
                if len(content) > LARGEST_FILE or total > LARGEST_TOTAL:
                    raise Refused("more bytes than it said")
        found[entry.filename] = content
    return found
```

Por los nombres de los comprimidos, anota cuáles esperas que rechace, y ejecútalo:

```bash
python open_archives.py
```

## Resultados esperados

El primer programa muestra los tamaños. El contenido más grande, 5 MB de ceros, viaja en 5 KB:

```text
good.zip        262 bytes
many.zip       2929 bytes
large.zip      4988 bytes
total.zip      3962 bytes
outside.zip     259 bytes
link.zip        140 bytes
false.zip      2068 bytes
twice.zip       261 bytes
```

Y el segundo:

```text
false.zip    refused: Bad CRC-32 for file 'scan.pdf'
good.zip     2 file(s) read
large.zip    refused: a file that is too large
link.zip     refused: a link
many.zip     refused: too many files
outside.zip  refused: a path that leaves the folder
total.zip    refused: too large in total
twice.zip    2 file(s) read
```

Mira `false.zip`. Su lista dice 100 bytes, y son 2.000.000. En nuestra ejecución, Python 3.12 se detuvo en el byte 100 y notó que la suma de control estaba mal, así que nuestra cuenta no tuvo que actuar. El programa `unzip` del mismo equipo creyó en el contenido y escribió los 2.000.000 de bytes. Mantén la cuenta: no depende de cómo se comporta una biblioteca.

## Errores comunes

Llamar primero a `extractall` y revisar la carpeta después: el disco ya está lleno. Limitar solo cada archivo: `total.zip` pasa con cuatro archivos bastante pequeños. Confiar en que la biblioteca limpia las rutas: la [documentación de Python](https://docs.python.org/3/library/zipfile.html#zipfile.ZipFile.extractall) dice que lo intenta, y aun así te pide inspeccionar el comprimido antes. Abrir los comprimidos que están dentro del comprimido: los límites empiezan de nuevo en cada nivel.

## Seguridad

Los comprimidos de la práctica son pequeños a propósito: unos pocos megabytes demuestran la idea. No crees ni descargues uno enorme "para ver", porque puede detener tu computadora, y nunca envíes uno a un servicio. Enviarlo es un ataque, aunque sea como prueba.

## Actividad guiada

1. `twice.zip` fue aceptado. Lista sus nombres con `python -m zipfile -l archives/twice.zip`. ¿Qué le pasa a quien lo extrae en Windows? Escribe una regla en `check_list` que lo rechace, y comprueba que `good.zip` todavía pasa.
2. El archivo de `large.zip` son solo ceros, no un PDF. Di por qué funciones de `app/documents.py` debería pasar cada contenido antes de que el portal lo guarde, y qué límite del pedido también cuenta aquí.
3. Bruno insiste en el ZIP. Dale a Nortefrio dos opciones, con el costo de cada una, y recomienda una.

Compara con la [respuesta](../answers/README.es.md#archivos-comprimidos).

## Resumen

Un comprimido son muchos archivos de fuera. Limita la cantidad, cada tamaño, el total y las rutas, y rechaza los enlaces, antes de escribir nada. Lee primero la lista, y después cuenta los bytes reales. Y pregunta si de verdad necesitas comprimidos.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Rutas que escapan](../paths-that-escape/README.es.md) · [Siguiente: Direcciones que vienen de visitantes](../addresses-from-visitors/README.es.md)

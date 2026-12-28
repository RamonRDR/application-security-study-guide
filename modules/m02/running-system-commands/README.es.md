# Ejecutar comandos del sistema

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Llamar a otro programa sin shell y sin dejar que una entrada se convierta en opción

## Prerrequisitos

[Inyección de SQL en el portal](../sql-injection-in-the-portal/README.es.md). Esta lección usa un script pequeño y no cambia el portal.

## Conceptos

A veces un backend llama a otro programa: para convertir una imagen, imprimir una etiqueta o hacer una copia de seguridad. Hay dos intérpretes en el camino.

- **El shell** (`sh`, `cmd.exe`) lee una línea de texto y la separa. Para él, `&&` empieza un segundo comando. En Python, solo entra cuando lo pides, con `shell=True` u `os.system`.
- **El propio programa** lee sus argumentos. Por convención, uno que empieza con `-` es una opción. Así que un valor puede cambiar lo que hace el programa, incluso sin shell.

La primera defensa es una lista de argumentos: Python entrega cada elemento al programa, y ningún shell los lee. La segunda es `--`, que muchos programas entienden como "no hay más opciones desde aquí". Si el programa no lo tiene, rechaza los valores que empiezan con `-`.

Antes de ambas, pregunta si necesitas el otro programa. Una biblioteca hace el mismo trabajo sin ninguna línea de comandos.

## Ejemplos

En `practice/m02/running-system-commands`, el programa `labels.py` muestra las etiquetas de Serra Azul que contienen un texto. Su opción `--every-company` es para los empleados. El script `find_label.py` lo llama de tres formas:

```python
subprocess.run(f'"{sys.executable}" "{PROGRAM}" {text}', shell=True, ...)
subprocess.run([sys.executable, str(PROGRAM), text], ...)
subprocess.run([sys.executable, str(PROGRAM), "--", text], ...)
```

`sys.executable` es el Python en ejecución, así que el ejemplo sirve para Linux y Windows. Ve a la carpeta del script, predice cada resultado y ejecuta:

```bash
cd ../application-security-study-guide/practice/m02/running-system-commands
python find_label.py shell "tape && echo this also ran"
python find_label.py list "tape && echo this also ran"
python find_label.py list "--every-company"
python find_label.py separator "--every-company"
```

## Resultados esperados

```text
Serra Azul: Packing tape
this also ran

(nothing found)

Serra Azul: Paper boxes
Serra Azul: Packing tape
Vale Verde: Wooden pallets
Vale Verde: Labels

(nothing found)
```

Las líneas en blanco separan los cuatro comandos. Con el shell, el visitante ejecutó un segundo comando, y podría ser cualquier comando que el usuario del servidor puede ejecutar. Con la lista, el mismo texto es solo una búsqueda extraña. Pero la lista no detuvo el tercer comando: el visitante recibió las etiquetas de la competidora, sin ningún carácter extraño. Después de `--`, el programa busca una etiqueta con el texto `--every-company` y no la encuentra.

Estas salidas son de Linux. Las tres funciones también tienen pruebas, que el proyecto ejecuta en Linux y Windows con cada cambio.

## Errores comunes

Poner comillas alrededor del texto y mantener el shell: el visitante puede enviar una comilla. `shlex.quote` lo resuelve para los shells de Linux y macOS, no para `cmd.exe`. Usar `text.split()` para armar la lista: los espacios del visitante crean argumentos nuevos. Llamar a un archivo `.bat` o `.cmd` en Windows: el sistema puede iniciar un shell aunque uses una lista, como [advierte la documentación de Python](https://docs.python.org/3/library/subprocess.html). Olvidar `timeout`: un programa que espera para siempre retiene la petición.

## Seguridad

El segundo comando de la demostración es `echo`, que solo muestra un texto. Con eso basta. Ejecútalo solo en tu terminal y nunca pongas `find_label.py` detrás de una dirección.

## Actividad guiada

Un colega quiere que el portal haga una copia comprimida de un documento. Revisa este código:

```python
def pack(folder, name):
    os.system(f"cd {folder} && tar -czf copy.tar.gz {name}")
```

1. ¿Qué partes puede elegir un visitante? Da un nombre inofensivo que demuestre cada uno de los dos problemas de esta lección.
2. Reescríbelo con `subprocess.run`, sin shell, sin `cd` y con un límite de tiempo.
3. Escribe una versión que no llame a ningún programa.

Compara con la [respuesta](../answers/README.es.md#ejecutar-comandos-del-sistema).

## Resumen

Prefiere una biblioteca. Si necesitas otro programa, pasa una lista y nunca un shell, pon `--` antes de los valores de otras personas, o rechaza los que empiezan con `-`, y define un límite de tiempo.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Inyección de SQL en el portal](../sql-injection-in-the-portal/README.es.md) · [Siguiente: Plantillas que vienen de usuarios](../templates-from-users/README.es.md)

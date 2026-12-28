# Un secreto en el historial

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Encontrar un secreto en el código y en el historial de Git y actuar en el orden correcto

## Prerrequisitos

[Cambiar una clave en uso](../changing-a-key-in-use/README.es.md) y Git.

## Conceptos

Sacaste la clave del código e hiciste un commit. Alguien dice "está corregido". Pero Git guarda todas las versiones, y ese es su trabajo. Quien tiene el repositorio abre el commit del mes pasado y lee la clave. Si el repositorio fue público por un minuto, un programa ya pudo haberlo copiado.

El orden de las acciones importa más que la velocidad de cada una:

1. **Cambia el secreto.** Crea otro y haz que el viejo deje de funcionar. Desde aquí, el texto en el historial no abre nada. La lección anterior mostró cómo.
2. **Comprueba su uso.** Busca en los logs del servicio quién lo usó, desde que entró en el repositorio hasta que dejó de funcionar. La respuesta dice si hay un incidente mayor.
3. **Busca los demás.** La misma persona, en la misma semana, pudo hacerlo en otro archivo o rama.
4. **Solo entonces, piensa en el historial.** Reescribirlo cambia los commits de todos y no alcanza los clones, los forks ni las copias de seguridad. La [documentación de GitHub](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository) también dice que hay que cambiar primero el secreto, y que después de eso muchas veces no hace falta reescribir.

Los datos que no se pueden cambiar son distintos. Una lista de teléfonos en el historial no se puede "cambiar", así que ahí reescribir puede valer su costo.

## Ejemplos

El script `make_history.py` crea un repositorio pequeño con una clave inventada que alguien "borró". Ejecútalo desde `my-stockgate` y entra en la carpeta nueva:

```bash
python ../application-security-study-guide/practice/m06/a-secret-in-the-history/make_history.py ../history-practice
cd ../history-practice
git log --oneline
cat send.py
```

El código está limpio hoy. Todos los secretos inventados de la práctica empiezan con `practice-only`. Busca en dos lugares: `git grep` lee los archivos de ahora, y `git log -S` encuentra los commits en los que cambió el número de veces que aparece un texto. `--all` incluye todas las ramas:

```bash
git grep -n practice-only
git log --all --oneline -S practice-only
```

## Resultados esperados

Las fechas son fijas, así que tus commits tienen los mismos números:

```text
37b2296 Describe the reports
9b34a39 Remove the key from the code
823dfe2 Explain how to test
9297f80 Send the report of the month
ba04ae6 Start the reports
```

La primera búsqueda encuentra la clave en un archivo que nadie recordó, y está ahí hoy:

```text
notes.txt:1:To test by hand, use the header X-Report-Key: practice-only-blue-otter
```

La segunda encuentra cuatro commits. Uno de ellos, `1ee8368`, no estaba en la lista de arriba:

```text
9b34a39 Remove the key from the code
1ee8368 Try the new server
823dfe2 Explain how to test
9297f80 Send the report of the month
```

## Errores comunes

Buscar solo en los archivos de ahora: el caso principal de esta lección no aparece. Olvidar `--all`: la rama que nadie integró no aparece. Hacer privado el repositorio y detenerse ahí: las copias hechas antes siguen fuera. Reescribir el historial primero: la clave sigue funcionando durante todo ese trabajo. "already exists" en el script: borra la carpeta `history-practice` o elige otro nombre.

## Seguridad

Busca solo en repositorios que puedes leer, y nunca pruebes una clave que encontraste, ni "para ver si funciona": usarla es un acceso sin permiso. En el informe, escribe el lugar y las primeras letras, nunca el valor completo. Cuando buscas un secreto real, el comando queda en el historial de la terminal, así que busca una parte de él.

## Actividad guiada

1. Usa `git show` con los números de los commits. ¿Cuántos secretos distintos hay, dónde está cada uno, y desde qué commit hasta cuál estuvo cada uno en el código?
2. Ahora no conoces el prefijo. Encuentra los dos con `git log --all --oneline -G "(KEY|PASSWORD|TOKEN)"`, y di qué encuentra esta búsqueda sin necesidad y qué se le escapa.
3. Predice qué muestra cada uno de los dos últimos comandos, y después ejecútalos todos:

```bash
git clone --quiet . ../copy-practice
git branch -D try-new-server
git log --all --oneline -S practice-only-green
git -C ../copy-practice log --all --oneline -S practice-only-green
git show --oneline --stat 1ee8368
```

4. La clave de los informes es real, y hoy es viernes a las 17:00. Escribe tus primeras cinco acciones, en orden.

Compara con la [respuesta](../answers/README.es.md#un-secreto-en-el-historial).

## Resumen

Un commit que quita un secreto no lo quita del pasado. Cambia el secreto, comprueba quién lo usó, busca otros en todas las ramas y solo entonces decide sobre el historial. Nadie puede recuperar una copia que ya salió.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Cambiar una clave en uso](../changing-a-key-in-use/README.es.md) · [Siguiente: Guardar menos datos personales](../keeping-less-personal-data/README.es.md)

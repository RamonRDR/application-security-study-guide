# Contratos preliminares

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Versión 0.1.0. Ninguna integración está activa.

## Manifiesto del currículo

El [manifiesto](../../../../curriculum/manifest.json) es el inventario planificado, verificado con su [esquema](../../../../schemas/curriculum-manifest.schema.json).

- Los ID de las entradas siguen `mNN.semantic-slug` y no cambian con los títulos ni las traducciones.
- El orden es el de navegación. Los prerrequisitos solo apuntan a módulos y entradas anteriores, así que los ciclos son imposibles.
- Los títulos y objetivos existen en `en`, `pt-BR` y `es`, con el mismo número de objetivos.
- Una ruta planificada todavía no puede existir. Una entrada publicada necesita sus tres archivos, y una lección publicada también necesita la estructura fija de secciones.

## Referencia

Doce categorías, con 100 registros en total. Los campos de cada registro se definen en el Sprint 5.

## Stockgate

[Stockgate](../../../../stockgate/0.1/app/main.py) guarda la base de datos y los documentos en la carpeta de `STOCKGATE_DATA`, o en `data`. `GET /health` devuelve 200 y la versión. La versión tiene una sola fuente, `app/__init__.py`, y empieza con el nombre de la carpeta de la etapa. Cualquier otro equipo o nombre de host recibe 403. La [lista de fallos](../../../../stockgate/flaws.json) tiene los campos `id`, `module`, `fixedIn` y `owasp`; cada fallo abierto está marcado en el código con `PLANTED FLAW:` y su ID, y una etapa posterior elimina la marca junto con el fallo.

## Práctica

[`practice/check.py`](../../../../practice/check.py) recibe el ID de un fallo, o un módulo, y comprueba la copia de Stockgate del estudiante en la carpeta actual. Inicia copias nuevas de ese portal en `127.0.0.1`, con datos temporales y sin confiar en las cabeceras de un proxy. Primero ejecuta el ataque de cada fallo y después los usos de [`practice/uses.py`](../../../../practice/uses.py). Muestra cada problema y termina con 1 cuando hay alguno. Un ataque que no se pudo intentar, o que terminó en un error interno, también es un problema. Ejecuta el código del estudiante, siempre en el equipo del estudiante: CI nunca lo hace.

[`practice/fixes.json`](../../../../practice/fixes.json) tiene ejemplos de corrección, correctos y equivocados, con los problemas exactos que cada uno debe causar. `scripts/security_smoke.py` los demuestra en CI, y también que toda etapa supera los usos normales.

## Learning Hub

El consumidor, el lock y los casos negativos llegan en el Sprint 7.

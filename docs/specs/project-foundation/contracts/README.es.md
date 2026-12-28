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

Doce categorías, con 100 registros en total. El número de registros de cada categoría es el `targetEntries` del manifiesto. Cada categoría es una página de [`reference`](../../../../reference/README.es.md), y cada registro tiene un título único y estos campos, en este orden: para qué sirve, forma, ejemplo, cuidado y enlaces a la lección y a una página oficial. Los títulos y el código son iguales en los tres idiomas. [`tests/test_reference.py`](../../../../tests/test_reference.py) demuestra este contrato.

## Stockgate

[Stockgate](../../../../stockgate/0.1/app/main.py) guarda la base de datos y los documentos en la carpeta de `STOCKGATE_DATA`, o en `data`. `GET /health` devuelve 200 y la versión. La versión tiene una sola fuente, `app/__init__.py`, y empieza con el nombre de la carpeta de la etapa. Cualquier otro equipo o nombre de host recibe 403. La [lista de fallos](../../../../stockgate/flaws.json) tiene los campos `id`, `module`, `fixedIn` y `owasp`; cada fallo abierto está marcado en el código con `PLANTED FLAW:` y su ID, y una etapa posterior elimina la marca junto con el fallo. Desde la etapa 0.6, `STOCKGATE_FEED_KEYS`, `STOCKGATE_CARRIER_KEYS` y `STOCKGATE_CARRIERS` dan las claves y los transportistas conocidos, y sin ellas el portal rechaza. La etapa 1.0 escribe una línea JSON por cada evento de seguridad en `events/<day>.jsonl`, en la misma carpeta, y `python -m app.alerts` lee esos archivos. Su `.github/workflows/security.yml` es un ejemplo para leer, y GitHub no lo ejecuta desde ahí.

## Práctica

[`practice/check.py`](../../../../practice/check.py) recibe el ID de un fallo, o un módulo, y comprueba la copia de Stockgate del estudiante en la carpeta actual. Inicia copias nuevas de ese portal en `127.0.0.1`, con datos temporales y sin confiar en las cabeceras de un proxy. Primero ejecuta el ataque de cada fallo y después los usos de [`practice/uses.py`](../../../../practice/uses.py). Muestra cada problema y termina con 1 cuando hay alguno. Un ataque que no se pudo intentar, o que terminó en un error interno, también es un problema. Ejecuta el código del estudiante, siempre en el equipo del estudiante: CI nunca lo hace.

[`practice/fixes.json`](../../../../practice/fixes.json) tiene ejemplos de corrección, correctos y equivocados, con los problemas exactos que cada uno debe causar. `scripts/security_smoke.py` los demuestra en CI, y también que toda etapa supera los usos normales.

## Proyectos y evaluaciones

[`practice/exercise.py`](../../../../practice/exercise.py) inicia un proyecto o un desafío en una carpeta nueva y lo comprueba. Copia el trabajo, ejecuta ahí las pruebas fijas del ejercicio y nunca cambia la carpeta del estudiante. `test_attacks.py` intenta el fallo y `test_uses.py` usa el servicio con normalidad, así que una corrección que rompe la función se rechaza. Cuando el ejercicio pide pruebas, también planta defectos y espera que las pruebas del estudiante los detecten. En un documento, solo busca partes abiertas. Ejecuta el código de esa carpeta, así que úsalo solo con tu propio trabajo.

Cada `exercise.json` indica la etapa, cuando hay una, los problemas del inicio y los defectos plantados, con las pruebas que deben fallar. [`scripts/practice_contract.py`](../../../../scripts/practice_contract.py) demuestra todo eso. Los archivos equivocados a propósito lo dicen en sus primeras líneas. [`scripts/projects.py`](../../../../scripts/projects.py) compara las páginas de los proyectos con los archivos.

Los archivos de [`assessments`](../../../../assessments/quizzes.json) son la fuente de `quizzes`, `challenges` e `interviews`. Nadie edita esas páginas a mano: `python -m scripts.assessments --write` las crea, y CI rechaza una página diferente. Cada registro tiene un ID que no cambia y al menos una lección.

## Learning Hub

Un sitio usa un único commit aprobado, con un lock que guarda él mismo. El [contrato](../../../../integration/contract.json) lista los archivos de datos y las rutas congeladas, la [página de entrega](../../../learning-hub/handoff.es.md) tiene las reglas, y el [consumidor de referencia](../../../../scripts/consumer.py) las aplica. La CI comprueba que rechaza cada caso inválido.

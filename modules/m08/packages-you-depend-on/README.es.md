# Paquetes de los que dependes

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Comprobar si los paquetes tienen fallos conocidos y decidir qué actualizar primero

## Prerrequisitos

[Herramientas que leen código](../tools-that-read-code/README.es.md), con el entorno `.venv-tools`.

## Conceptos

Escribiste unas mil líneas del portal. FastAPI, Jinja2 y los demás traen muchas más, y un fallo ahí es un fallo de tu portal. No las escribiste, pero puedes saber cuándo alguien publica un fallo en ellas y decidir qué hacer.

Dos preguntas se parecen y tienen herramientas distintas:

- **¿Es este el mismo archivo que probamos?** Los hashes de M00 responden. Un archivo cambiado en el camino se rechaza, y un paquete que no está en la lista no entra por accidente.
- **¿Tiene esta versión un fallo conocido?** Una herramienta como pip-audit compara cada nombre y versión con una lista pública. La respuesta cambia con el día, aunque tu código no cambie.

Ninguna de las dos ve un fallo que nadie publicó, ni un paquete que era dañino desde su primer día. Por eso un paquete nuevo es una decisión, como en la [cadena de suministro de software](https://github.com/RamonRDR/git-study-guide/blob/v1.0.0/security/10-software-supply-chain/README.es.md), opcional.

Cuando hay varios hallazgos, ordénalos por cuatro hechos:

- **Alcance.** ¿Llama tu portal a la parte con el fallo, con datos de un visitante? ¿Hace falta iniciar sesión?
- **Severidad.** ¿Qué gana el atacante? El número publicado trata de un caso general, y no de tu portal.
- **Explotación conocida.** ¿Alguien ya lo usa? CISA mantiene un [catálogo](https://www.cisa.gov/known-exploited-vulnerabilities) de ellos, y [EPSS](https://www.first.org/epss/) estima la probabilidad para los próximos 30 días.
- **Costo.** Una actualización pequeña que pasa las pruebas puede salir hoy. Una versión mayor nueva necesita un plan, y quizá una protección temporal hasta entonces.

## Ejemplos

Audita los paquetes que el portal usa cuando funciona:

```bash
.venv-tools/bin/pip-audit --require-hashes --disable-pip -r requirements/runtime.txt
```

Para ver hallazgos sin ningún peligro, crea `old-versions.txt` con estas dos líneas. La herramienta solo lee el archivo. **Nunca lo instales**:

```text
jinja2==3.1.5
python-multipart==0.0.29
```

```bash
.venv-tools/bin/pip-audit --no-deps --disable-pip --aliases on --desc off -r old-versions.txt
```

## Resultados esperados

El 28 de diciembre de 2026, el primer comando respondió `No known vulnerabilities found`. El tuyo puede responder otra cosa, y esa es la idea: la lista crece todos los días. El segundo encontró esto, el mismo día (quitamos dos avisos y las líneas repetidas):

```text
Name             Version ID              Fix Versions Aliases
---------------- ------- --------------- ------------ -----------------------------------
jinja2           3.1.5   PYSEC-2026-1471 3.1.6        GHSA-cpwx-vrp4-4pq7, CVE-2025-27516
python-multipart 0.0.29  PYSEC-2026-3040 0.0.31       CVE-2026-53540, GHSA-v9pg-7xvm-68hf
python-multipart 0.0.29  PYSEC-2026-3036 0.0.30       GHSA-5rvq-cxj2-64vf, CVE-2026-53539
python-multipart 0.0.29  PYSEC-2026-3037 0.0.30       GHSA-6jv3-5f52-599m, CVE-2026-53538
```

La herramienta mostró cada hallazgo dos veces, así que el total que imprimió, 8, significa 4 fallos. Un fallo tiene varios nombres, porque distintas listas lo numeran. Los dos comandos terminan con un código: 0 sin hallazgos y 1 con ellos.

## Errores comunes

Ordenar solo por el número de la severidad: una "crítica" en una parte que nunca llamas puede esperar por una "media" en la página de inicio de sesión. Actualizar todo de una vez con `--fix`: cuando algo se rompe, no sabes qué paquete fue. Actualizar sin leer qué cambió. Ignorar un hallazgo para siempre, sin motivo y sin fecha. Auditar solo `runtime.txt` y olvidar que los paquetes de las pruebas también se ejecutan en tu equipo.

## Seguridad

Para conocer un fallo de un paquete, lee su página y mira tu código. No instales la versión vieja y no ejecutes un programa de internet que "demuestra" el fallo. La auditoría envía los nombres y las versiones de tus paquetes a un servicio público, así que pregunta antes de hacerlo con paquetes privados.

## Actividad guiada

1. Imagina que el portal usa las dos versiones viejas. Ejecuta el último comando con `--desc on` y lee cada descripción. Para cada uno de los cuatro fallos, busca en tu `app` y escribe su alcance. Pistas: ¿quién lee los formularios del portal, y hace falta iniciar sesión para eso? ¿Queda todavía una sandbox de plantillas?
2. Escribe el orden en que actualizarías, con una frase de motivo para cada paso, y qué haces antes y después de cada actualización.
3. Copia la línea de `h11` y su segundo hash de `requirements/runtime.txt` a `changed.txt`, en una sola línea, y cambia el último dígito del hash. Predice la respuesta del comando de abajo. ¿A cuál de las dos preguntas de esta lección responde?

```bash
.venv-tools/bin/python -m pip install --dry-run --no-deps --require-hashes -r changed.txt
```

Compara con la [respuesta](../answers/README.es.md#paquetes-de-los-que-dependes).

## Resumen

Los hashes dicen que el archivo es el mismo, y la auditoría dice qué se sabe de él hoy. Repite la auditoría aunque el código no cambie. Ordena los hallazgos por alcance, severidad, explotación conocida y costo, lee antes de actualizar y dale un motivo y una fecha a lo que espera.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Herramientas que leen código](../tools-that-read-code/README.es.md) · [Siguiente: Una lista de componentes](../a-list-of-components/README.es.md)

# Auditoría

[English](audit.md) · [Português](audit.pt-BR.md) · [Español](audit.es.md)

## Sprint 1

Verificado localmente el 28/12/2026 en Linux:

- El validador de la fundación, el validador del currículo y las pruebas unitarias pasan, solo con la biblioteca estándar.
- Stockgate 0.1 supera sus 36 pruebas, y los 22 ataques funcionan contra él, cada uno con una copia nueva del portal.
- Todo enlace del mapa de superposición lleva a un archivo que existe en la release publicada, en los tres idiomas.

Los ataques hablan HTTP directamente: no se usó ningún navegador en este sprint. Todavía no existe ninguna corrección, así que nada aquí demuestra que un ataque quede detenido.

Repositorio verificado por lectura el 28/12/2026: público, MIT, `main` en `458f0fd`. El ruleset `main protection` (30489966) está activo y exige los cuatro checks en modo estricto.

Este registro no verifica: los runners de GitHub ni Codex Review. Su evidencia queda en el PR.

## Sprint 2

El Sprint 1 se cerró el 28/12/2026: el PR 2 entró por squash como `3f0d284`, con los cuatro checks obligatorios en verde en `main`.

Verificado localmente el 28/12/2026 en Linux:

- Los comandos de M00 se ejecutaron en una carpeta separada, como hace un estudiante, y las salidas mostradas vienen de ellos. El código de las dos últimas lecciones se extrajo de los archivos publicados y se ejecutó.
- El verificador da la respuesta exacta esperada en los nueve ejemplos de corrección. Acepta una corrección equivocada que la última lección muestra a propósito, para enseñar el límite de un verificador.
- El comentario con `<b>` se abrió en Chromium, y la palabra aparece en negrita.

No verificado: la instalación de Python, que se leyó en la documentación oficial, y los comandos PowerShell, que no se ejecutaron.

## Sprint 3

El Sprint 2 se cerró el 28/12/2026: el PR 3 entró por squash como `5747c88`, con los cuatro checks obligatorios en verde en `main`.

Verificado localmente el 28/12/2026 en Linux:

- El código de M02 y M03 se extrajo de las lecciones publicadas en inglés y se aplicó en una sola carpeta, del final de M00 al final de M03. Las pruebas que demuestran un fallo fallaron antes de la corrección y pasaron después de ella. El verificador aceptó los dos módulos.
- El modelo de amenazas de M01 se escribió a partir del comportamiento y del código de la etapa 0.1. Sus dos diagramas se dibujaron con Mermaid en Chromium, y no en GitHub.
- El comportamiento de la cookie de sesión se vio en Chromium 159, en una dirección local sin HTTPS.
- Se encontró y corrigió un defecto de Stockgate en las tres etapas: la respuesta salía antes de guardar los datos, así que la petición siguiente todavía podía ver los datos antiguos.

Límites conocidos de la etapa 0.3, que las lecciones explican: una contraseña probada contra muchos nombres pasa, el segundo factor no tiene recuperación, su secreto se guarda como texto plano y las sesiones vencidas siguen en la tabla.

No verificado: los comandos PowerShell, que no se ejecutaron, y el segundo factor con una aplicación de teléfono real.

## Sprint 4

El Sprint 3 se cerró el 28/12/2026: el PR 4 entró por squash como `1282ea9`, con los cuatro checks obligatorios en verde en `main`.

Verificado localmente el 28/12/2026 en Linux:

- El código de M04, M05 y M06 se extrajo de las lecciones publicadas en inglés y se aplicó en una sola carpeta, del final de M03 al final de M06, con una base de datos que ya tenía datos. Las pruebas que demuestran un fallo fallaron antes de la corrección y pasaron después de ella. El verificador aceptó de M02 a M06 al final.
- Los ataques de M05 se hicieron en Chromium 159, entre dos puertos del mismo equipo: el script en un comentario, el formulario de otro sitio y la página dentro de otra página. Funcionaron antes de la corrección y se detuvieron después de ella.
- El ataque a las contraseñas guardadas ahora también prueba la sal que se guarda con cada hash, porque antes un hash rápido con sal pasaba.

Límites conocidos de la etapa 0.5, que las lecciones explican: las contraseñas tienen un hash rápido, la clave del feed está en el código, y las sesiones y cartas antiguas se quedan en la base de datos. M06 corrige los tres en la copia del estudiante. La etapa 0.6 terminada llega en el Sprint 5, junto con M07.

No verificado: los comandos PowerShell, que no se ejecutaron, y otros navegadores.

## Sprint 5

El Sprint 4 se cerró el 28/12/2026: el PR 5 entró por squash como `e26a487`, con los cuatro checks obligatorios en verde en `main`.

Verificado localmente el 28/12/2026 en Linux:

- El código de M07 y M08 se extrajo de las lecciones publicadas en inglés y se aplicó en una sola carpeta, del final de M06 al final de M08, con una base de datos y documentos de una etapa anterior. Los documentos cambiaron de lugar sin pérdida. Las pruebas de las etapas terminadas pasaron allí, y el verificador atacó los 22 fallos y no encontró problemas.
- El cliente de salida se probó con dos servidores locales con certificados propios: aceptó el nombre correcto y rechazó el certificado de otro nombre.
- Los comandos del pipeline de ejemplo se ejecutaron uno por uno, y zizmor leyó el archivo sin ningún hallazgo. Ese día pip-audit no conocía fallos en los paquetes fijados, y esa respuesta puede cambiar.
- Se abrieron todas las páginas oficiales de la referencia. Sus ejemplos vienen de Stockgate o dicen que son inventados.
- Cuatro ataques son ahora más fuertes: una ruta completa y la barra de Windows, un dibujo con script, otros nombres del mismo equipo y un log que guarda la contraseña probada.

Límites conocidos de la etapa 1.0, que las lecciones explican: un documento no pasa por un antivirus, un cambio de precio o de perfil no deja evento, una dirección todavía puede probar muchos nombres, y nadie lee las alertas si una persona o una programación no las ejecuta.

No verificado: los comandos PowerShell, que no se ejecutaron, y el pipeline de ejemplo en GitHub.

## Sprint 6

El Sprint 5 se cerró el 28/12/2026: el PR 6 entró por squash como `f48f175`, con los cuatro checks obligatorios en verde en `main`.

Verificado localmente el 28/12/2026 en Linux:

- Las pruebas fijas aceptan las 20 respuestas de los proyectos y desafíos, y rechazan los 20 inicios y los 126 defectos plantados, cada uno con exactamente las pruebas esperadas. CI lo repite todo en Ubuntu, y las respuestas y los inicios en Windows.
- Donde el inicio tiene un fallo, también se intentó a mano contra el servicio en ejecución, antes y después de la corrección. Las salidas de las soluciones vienen de esas ejecuciones. El proyecto de los comentarios se abrió en Chromium.
- Las pruebas de peticiones simultáneas deciden el orden ellas mismas. Cada una se ejecutó al menos 20 veces, con el mismo resultado.
- Las respuestas de 16 quizzes se demuestran ejecutándolas, y CI lo repite en los dos sistemas. Las demás se revisaron con lectura, algunas con la documentación.
- Las personas, las empresas, los logs y las direcciones son inventados. Todo ataque se queda en la máquina del estudiante.

No verificado: los proyectos y desafíos en una máquina Windows, paso a paso como un estudiante; allí CI ejecuta solo sus pruebas. Ningún archivo CSV se abrió en una hoja de cálculo real. Ninguna otra persona hizo un proyecto de principio a fin, y ninguna persona externa revisó las respuestas modelo. Las horas de cada proyecto son estimaciones. Pasar el verificador no demuestra que un servicio es seguro: cada página dice lo que el verificador no ve.

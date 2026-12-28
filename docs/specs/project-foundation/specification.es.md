# Especificación

[English](specification.md) · [Português](specification.pt-BR.md) · [Español](specification.es.md)

Meta: v1.0.0, ID de la guía `application-security-study-guide`, pública bajo la licencia MIT. Al terminar la guía, el estudiante puede demostrar un fallo de una aplicación web con una prueba, corregir su causa, mostrar que el ataque se detuvo y explicar el riesgo que queda.

## Alcance

- **Incluido:** modelado de amenazas, inyección, sesiones, recuperación de contraseña, segundo factor, control de acceso, XSS, CSRF, criptografía aplicada, subida de archivos, SSRF, webhooks, dependencias, análisis de código, logs de seguridad y respuesta a incidentes.
- **No incluido:** ataques a sistemas de otras personas, intrusión en redes, malware, ingeniería social, seguridad de la nube, Kubernetes, aplicaciones móviles, certificaciones, macOS y servicios de pago.

## Prerrequisitos

- **Necesario:** Python, SQL, HTTP, una primera API con FastAPI y pruebas automatizadas, en nivel básico.
- **Ayuda:** Git, contenedores, GitHub Actions y un proyecto completo de backend.
- **Herramientas:** Python 3.12, Git y un navegador actual. Cada lección también se puede leer sin instalar nada.
- **Coste:** ninguno.

## Metas por seniority

Son metas de estudio, sin promesa de empleo ni certificación.

- **Junior:** reconoce los fallos comunes, escribe una prueba que demuestra uno y lo corrige.
- **Mid-level:** protege sesiones, permisos, subidas de archivos e integraciones y explica lo que una herramienta no encuentra.
- **Senior:** modela amenazas, las ordena por riesgo, revisa un servicio heredado y dirige la respuesta a un incidente.

## Etapas

Cada etapa funciona por sí sola. Consulta la [ADR-0005](../../adr/0005-stockgate-project.es.md).

| Etapa | Después de | Qué cambia |
|---|---|---|
| 0.1 | M00 | El portal funciona, con todos los fallos plantados abiertos |
| 0.2 | M02 | Entradas, consultas, plantillas y mensajes de error corregidos |
| 0.3 | M03 | Inicio de sesión, sesiones y recuperación de contraseña corregidos |
| 0.4 | M04 | Permisos por pedido, función, campo y empresa |
| 0.5 | M05 | Páginas protegidas en el navegador |
| 0.6 | M07 | Almacenamiento de contraseñas, secretos, archivos e integraciones corregidos |
| 1.0 | M08 | Log de seguridad, verificaciones en el pipeline y plan de respuesta |

M01 entrega el modelo de amenazas del portal y no cambia el código.

## Currículo planificado

| ID | Módulo | Entradas |
|---|---|---:|
| M00 | Primeros pasos | 7 |
| M01 | Modelado de amenazas | 8 |
| M02 | Entradas e inyección | 8 |
| M03 | Identidad y sesiones | 8 |
| M04 | Control de acceso | 8 |
| M05 | Defensas del navegador | 7 |
| M06 | Criptografía y secretos | 7 |
| M07 | Archivos e integraciones | 8 |
| M08 | Verificación y respuesta | 7 |
| M09 | Proyectos prácticos | 8 |
| M10 | Referencia de seguridad | 12 |
| M11 | Práctica y entrevistas técnicas | 8 |

Total: 96 entradas planificadas (68 lecciones, 8 proyectos, 12 categorías de referencia, 8 capítulos de evaluación). El [manifiesto](../../../curriculum/manifest.json) indica cuáles están publicadas.

## Proyectos

- Junior: Búsqueda sin inyección. Demostrar y corregir la inyección de SQL en la búsqueda de un catálogo pequeño.
- Junior: Pedidos solo para su dueño. Hacer que cada ruta de un servicio de pedidos compruebe quién es el dueño del pedido.
- Junior: Comentarios sin scripts. Mostrar comentarios como texto en todos los lugares de una página y añadir una política como segunda defensa.
- Mid-level: Servicio de recuperación de contraseña. Construir una recuperación de contraseña que resiste la adivinación, la reutilización y el descubrimiento de nombres.
- Mid-level: Envío de documentos. Recibir, guardar y entregar documentos sin confiar en su nombre, tipo o tamaño.
- Mid-level: Receptor de webhook firmado. Recibir avisos firmados, rechazar los antiguos y los repetidos y cambiar la clave sin perder ninguno.
- Senior: Revisión de un servicio heredado. Revisar un servicio que no escribiste, informar sus fallos por riesgo y corregir los peores.
- Senior: Incidente, de la alerta al informe. Reconstruir un ataque a partir de los logs, contenerlo, corregir el fallo y escribir el informe.

Perfil Standard: 36 quizzes (12/12/12), 12 desafíos (4/4/4), 24 preguntas técnicas (8/8/8), 8 proyectos (3/3/2) y 3 simulacros de entrevista (1/1/1; 30/45/60 minutos), en el orden Junior/Mid-level/Senior. Son 75 registros de evaluación más 8 proyectos. Los idiomas no multiplican los recuentos, y la dificultad se registra por separado de la seniority recomendada.

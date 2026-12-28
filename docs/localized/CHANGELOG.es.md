# Changelog

[English](../../CHANGELOG.md) · [Português](CHANGELOG.pt-BR.md) · [Español](CHANGELOG.es.md)

## 1.0.0

[Notas de la versión](../releases/v1.0.0.es.md)

La primera versión tiene el currículo completo en tres idiomas, las siete etapas de Stockgate, las carpetas de práctica, los proyectos, la referencia, las evaluaciones, el contrato de integración y la identidad visual V1.

### Historial del desarrollo

- Documentos básicos, un pequeño programa de ejemplo con sus defensas probadas y CI en Ubuntu y Windows.
- Sprint 1: documentos de fundación, diez ADR, el currículo planificado (12 módulos, 96 entradas) con su esquema y validador, el mapa de superposición y Stockgate 0.1 con 22 fallos plantados y un ataque para cada uno, que reemplaza el programa de ejemplo.
- Sprint 2: M00 con siete lecciones y respuestas, y el verificador que el estudiante usa en su propia copia de Stockgate: ataca la copia y después la usa de 13 formas normales. CI lo demuestra con nueve ejemplos de corrección, correctos y equivocados.
- Sprint 3: M01 Modelado de amenazas, M02 Entradas e inyección y M03 Identidad y sesiones, con 24 lecciones y respuestas. Stockgate 0.2 y 0.3 corrige ocho fallos y suma una búsqueda ordenada, límites, sesiones aleatorias y un segundo factor. El verificador se demuestra con 28 ejemplos de corrección.
- Sprint 4: M04 Control de acceso, M05 Defensas del navegador y M06 Criptografía y secretos, con 22 lecciones y respuestas. Stockgate 0.4 y 0.5 corrige siete fallos, decide todos los permisos en una tabla, deja que los empleados aprueben un pedido y defiende las páginas en el navegador. El verificador se demuestra con 52 ejemplos de corrección.
- Sprint 5: M07 Archivos e integraciones y M08 Verificación y respuesta, con 15 lecciones y respuestas, y M10 Referencia de seguridad, con 100 registros. Stockgate 0.6 comprueba los documentos, llama solo a transportistas conocidos, exige avisos firmados y limita el trabajo costoso. Stockgate 1.0 cierra el último fallo con un registro de seguridad y alertas, y trae un pipeline de ejemplo, una página para avisos de fallos y un plan para incidentes. El verificador se demuestra con 68 ejemplos de corrección.
- Sprint 6: M09 Proyectos prácticos, con ocho proyectos y soluciones comentadas, y M11 Práctica y entrevistas técnicas, con 36 quizzes, 12 desafíos, 24 preguntas técnicas y tres simulacros de entrevista, todos con respuestas. `practice/exercise.py` inicia y comprueba los proyectos y los desafíos. CI demuestra que cada respuesta pasa, que cada inicio no pasa y que 126 defectos plantados se rechazan, y ejecuta 16 quizzes.
- Sprint 7: una revisión final de toda la guía, el contrato de integración, la página de handoff y un consumidor de referencia que rechaza contenido cambiado o inseguro. Ninguna lección tuvo que cambiar.
- Sprint 8: la identidad visual, con un escudo con una marca de verificación en magenta, el README final en los tres idiomas, la página del currículo completo y comprobaciones que los comparan con sus datos.
- Sprint 9: notas de la versión en los tres idiomas, con sus números comparados con el currículo, y la versión en el README. `stockgate/portal.py` espera al portal de una forma más segura al iniciar. Las lecciones no cambiaron.

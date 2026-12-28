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

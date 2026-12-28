# Auditoría

[English](audit.md) · [Português](audit.pt-BR.md) · [Español](audit.es.md)

## Sprint 1

Verificado localmente el 28/12/2026 en Linux:

- El validador de la fundación, el validador del currículo y las pruebas unitarias pasan, solo con la biblioteca estándar.
- Stockgate 0.1 supera sus 27 pruebas, y los 22 ataques funcionan contra él, cada uno con una copia nueva del portal.
- Todo enlace del mapa de superposición lleva a un archivo que existe en la release publicada, en los tres idiomas.

Los ataques hablan HTTP directamente: no se usó ningún navegador en este sprint. Todavía no existe ninguna corrección, así que nada aquí demuestra que un ataque quede detenido.

Repositorio verificado por lectura el 28/12/2026: público, MIT, `main` en `458f0fd`. El ruleset `main protection` (30489966) está activo y exige los cuatro checks en modo estricto.

Este registro no verifica: los runners de GitHub ni Codex Review. Su evidencia queda en el PR.

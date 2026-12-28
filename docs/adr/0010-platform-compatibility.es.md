# Plataformas y versiones

[English](0010-platform-compatibility.md) · [Português](0010-platform-compatibility.pt-BR.md) · [Español](0010-platform-compatibility.es.md)

**Estado:** propuesta en el PR de fundación y aceptada solo con su squash autorizado.

CI verifica Python 3.12 en los runners `ubuntu-latest` y `windows-latest` de GitHub. Las etiquetas de los runners y sus programas cambian con el tiempo, así que un resultado vale para la fecha de su ejecución. Los ataques hablan HTTP directamente y no abren un navegador: una lección sobre una defensa del navegador dice qué se vio en un navegador real y en cuál. macOS y las máquinas ARM no se prueban en CI, y la guía lo indica. Los comandos se muestran en Bash y PowerShell cuando son distintos.

Las categorías siguen el OWASP Top 10 de 2025. La guía enlaza los documentos de OWASP y los explica con texto propio, porque su licencia (CC BY-SA) no es la licencia de esta guía.

Los cambios pasan por un ADR revisado, y las versiones anteriores se conservan.

# Stockgate, sus etapas y sus fallos

[English](0005-stockgate-project.md) · [Português](0005-stockgate-project.pt-BR.md) · [Español](0005-stockgate-project.es.md)

**Estado:** propuesta en el PR de fundación y aceptada solo con su squash autorizado.

Un solo proyecto atraviesa toda la guía: Stockgate, el portal de proveedores de una empresa ficticia. Los proveedores inician sesión, ven sus pedidos, comentan y envían documentos. Tiene siete etapas, de 0.1 a 0.6 y la 1.0. Cada una es una copia completa en su propia carpeta, `stockgate/<etapa>`, que funciona y supera sus propias pruebas. Una etapa terminada es la solución de sus módulos y el punto de partida de los siguientes.

La etapa 0.1 tiene abiertos todos los fallos plantados. El archivo [flaws.json](../../stockgate/flaws.json) da a cada fallo un ID, el módulo que lo enseña, la etapa que lo corrige y su categoría en el OWASP Top 10 de 2025. El archivo [attacks.py](../../stockgate/attacks.py) tiene un ataque para cada fallo. La verificación ejecuta todos los ataques contra todas las etapas: el ataque debe funcionar mientras el fallo está abierto y debe quedar detenido después de la corrección. Las pruebas de cada etapa demuestran que el portal sigue haciendo su trabajo después de la corrección.

Las copias repiten código a propósito, para que el estudiante lea una carpeta y no un historial de parches. La lista contiene los fallos que la guía plantó. No promete que el portal no tenga otro.

Stockgate usa SQLite y páginas generadas en el servidor, para que todo funcione igual en Linux y Windows sin instalar un servidor y para que las defensas del navegador tengan páginas reales que proteger. No copia los proyectos de inventario de las otras guías.

Los cambios pasan por un ADR revisado, y las versiones anteriores se conservan.

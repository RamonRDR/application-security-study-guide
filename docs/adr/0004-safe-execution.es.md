# Ejecución segura de los ataques

[English](0004-safe-execution.md) · [Português](0004-safe-execution.pt-BR.md) · [Español](0004-safe-execution.es.md)

**Estado:** propuesta en el PR de fundación y aceptada solo con su squash autorizado.

Esta guía enseña defensa y muestra un ataque solo para demostrar que un fallo es real y que su corrección funciona. Todo ataque es pequeño, está comentado, se publica con su corrección y se dirige a Stockgate en el equipo del propio estudiante. El portal escucha en `127.0.0.1` y rechaza cualquier otro equipo o nombre, en todas las etapas. Un fallo que podría dar el control del equipo del estudiante queda en una forma limitada: una plantilla se ejecuta en un sandbox, y una subida nunca escribe fuera de su carpeta. La guía no tiene herramientas de ataque masivo, evasión, objetivos reales ni malware. Las primeras lecciones explican el permiso: probar un sistema sin el permiso de su dueño puede ser un delito.

Las personas, las empresas, las contraseñas y las claves son inventadas y no protegen nada. Cada fallo plantado está marcado en el código con su ID. CI ejecuta solo el código fijo versionado en este repositorio, nunca código de estudiantes, con permiso de solo lectura, y cada ataque tiene una carpeta de datos desechable.

Los cambios pasan por un ADR revisado, y las versiones anteriores se conservan.

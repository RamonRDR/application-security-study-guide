# Paquetes y versiones fijadas

[English](0003-dependency-policy.md) · [Português](0003-dependency-policy.pt-BR.md) · [Español](0003-dependency-policy.es.md)

**Estado:** propuesta en el PR de fundación y aceptada solo con su squash autorizado.

Stockgate usa FastAPI, Jinja2, python-multipart, Uvicorn, pytest y el SQLite de Python. Todas las etapas comparten un solo conjunto de paquetes bloqueados en `stockgate/requirements`, con versiones exactas y hashes para Linux y Windows. Un paquete entra en el bloqueo solo en el sprint que lo usa. Los fallos de la guía están plantados en su propio código: nunca instala un paquete con un fallo conocido para enseñar sobre él. Las actions se fijan por el SHA completo del commit. Los ataques, los validadores y sus pruebas usan solo la biblioteca estándar de Python. Las versiones se revisan antes de cada release, y una actualización es un PR enfocado.

Los cambios pasan por un ADR revisado, y las versiones anteriores se conservan.

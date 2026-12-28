# Servicio de recuperación de contraseña

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Construir una recuperación de contraseña que resiste la adivinación, la reutilización y el descubrimiento de nombres.

**Nivel:** Mid-level · **Tiempo:** 6-8 horas · **Antes:** [Recuperación segura de contraseña](../../modules/m03/safe-password-reset/README.es.md), [Números que nadie adivina](../../modules/m06/numbers-nobody-can-guess/README.es.md)

## Contexto

Una escuela de música tiene un login y ninguna forma de recuperar una contraseña. Hoy los alumnos llaman a la secretaría, y la secretaría cambia la contraseña por teléfono, para cualquiera que sepa un nombre. Vas a escribir la recuperación, desde la solicitud hasta la contraseña nueva.

El login, el hash de las contraseñas y la bandeja de salida están listos. Las tablas y `app/reset.py` son tuyos. La página que lee el enlace es de otro equipo, así que escribes solo la API.

Hay una diferencia con el portal. La secretaría cuenta que algunos alumnos piden enlaces en nombre de otros, por broma. Tu límite tiene que proteger el buzón, y no puede dejar al dueño sin una manera de entrar.

## Requisitos

1. `POST /reset/request` con `{"name"}` responde siempre 202 con el mismo cuerpo, para un nombre que existe o no, también por encima del límite.
2. La ruta llama a `ask(db, name)`, que hace los mismos comandos en la base de datos para cualquier nombre y no envía nada. Después de la respuesta, `deliver(db, outbox, now)` hace el resto y usa `outbox.send_link(name, token)`.
3. Un token tiene al menos el tamaño de `secrets.token_urlsafe(32)`. Nada en la carpeta de los datos tiene el token, excepto la bandeja de salida de práctica.
4. Un enlace funciona durante 30 minutos, y a los 30 minutos se detiene. Cambia la contraseña una vez.
5. Una persona tiene como máximo 3 enlaces que funcionan. Por encima de eso, no se envía nada. Una solicitud nueva nunca cancela un enlace enviado, así que, siempre que el límite detiene un mensaje, hay en el buzón un enlace que funciona. La contraseña antigua también sigue funcionando hasta el cambio.
6. `POST /reset/confirm` con `{"token"}` responde 200 y `{"seconds"}`, el tiempo que queda, y no gasta el enlace.
7. `POST /reset/password` con `{"token", "password"}` responde 204. Termina todas las sesiones de la persona, cancela los otros enlaces de la persona y llama a `outbox.send_warning(name)`. Nadie más lo nota. Una contraseña con menos de 12 caracteres recibe 422 y no gasta el enlace.
8. Un token incorrecto, viejo o usado recibe 400 en las dos rutas. Después de 10 de ellos en 15 minutos, contados juntos, esa dirección recibe 429 con `Retry-After`, incluso con un token bueno. Los rechazos con 429 no se cuentan. Otras direcciones no notan nada.
9. La hora viene de `request.app.state.clock()`, y el costo del hash de `request.app.state.cost`, porque el verificador cambia los dos.

## Inicio

Ejecuta los dos comandos en la carpeta de la guía, con el entorno de tu Stockgate activo. El primero crea el proyecto al lado de la guía. El segundo lo comprueba tantas veces como quieras, y nunca lo cambia:

```bash
python practice/exercise.py start m09/password-reset-service ../password-reset-service
python practice/exercise.py check m09/password-reset-service ../password-reset-service
```

En la carpeta nueva, `python -m app` inicia el servicio en `http://127.0.0.1:8010`, y Ctrl+C lo detiene. Lo que guarda queda en la carpeta `data`. Detén el servicio y borra esa carpeta para empezar de nuevo.

Los mensajes están en `data/outbox.jsonl`. Las personas son `ines`, `tomas` y `rita`, y sus contraseñas de práctica están en `app/database.py`. Si cambias las tablas, borra `data`. Empieza con un dibujo de la vida de un enlace: qué eventos lo crean, lo terminan o lo dejan como está. Después escribe las tablas.

## Qué ve el verificador

El verificador recorre todo el camino, mueve el reloj, pide en nombre de otros cada cinco minutos durante una hora y compara los comandos de `ask` para dos nombres. Busca el token dentro de los archivos.

No mide el tiempo real y no envía dos peticiones en el mismo momento con un enlace. Explícate, con tu código abierto, por qué falla la segunda. La [solución](solution/README.es.md) tiene nuestra explicación.

## Rúbrica

| Criterio | Falta trabajo | Bien | Muy bien |
|---|---|---|---|
| Descubrimiento de nombres | El cuerpo o el estado es diferente | Misma respuesta, y la búsqueda del nombre viene después | Dice qué diferencias de tiempo todavía podrían existir |
| Vida del enlace | Algún evento deja abierto un enlace viejo | El tiempo, el uso y el cambio de contraseña lo terminan | Un comando decide entre dos usos simultáneos |
| Límites | Un extraño puede cerrar la puerta del dueño | El dueño siempre tiene un enlace | Los números tienen un motivo, y sabes decir cuál |
| Secretos | El token está en la base de datos o en un log | Solo se guarda el hash | Sabes decir por qué aquí basta un hash rápido |

## Extensiones

1. Alguien envía un millón de solicitudes con nombres inventados. ¿Qué se llena, y qué añades?
2. La escuela añadirá un segundo factor. ¿Qué hace la recuperación con él?

---

[Guía](../../docs/localized/README.es.md) · [Solución](solution/README.es.md) · [Anterior: Comentarios sin scripts](../comments-without-scripts/README.es.md) · [Siguiente: Envío de documentos](../document-upload/README.es.md)

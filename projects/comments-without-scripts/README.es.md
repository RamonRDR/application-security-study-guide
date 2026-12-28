# Comentarios sin scripts

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Mostrar comentarios como texto en todos los lugares de una página y añadir una política como segunda defensa.

**Nivel:** Junior · **Tiempo:** 4-6 horas · **Antes:** [Política de contenido (CSP)](../../modules/m05/content-security-policy/README.es.md)

## Contexto

Un grupo de senderismo tiene una página para cada sendero, y los visitantes dejan comentarios: el puente está cerrado, lleva agua, aquí están mis fotos. Cualquiera escribe, sin login. La página también tiene un script pequeño, que muestra solo los comentarios con una palabra.

El mismo comentario aparece en cuatro lugares de la página: como texto, dentro de un atributo, como datos para el script y como enlace. Cada lugar tiene sus reglas, y la página las rompe de cuatro maneras diferentes. Un comentario extraño ya está en la base de datos.

Repara los cuatro, y después añade una política que proteja la página el día en que alguien se equivoque otra vez. Al grupo le gustan su `<3` y sus acentos, y no acepta perderlos.

## Requisitos

1. Cada comentario es un `article` con la clase `comment` y el atributo `data-author`, que tiene el nombre completo. El texto está en un `p` con la clase `text`. Los dos aparecen como se escribieron.
2. Un comentario nunca añade un elemento o un atributo a la página. Todos los comentarios añaden los mismos.
3. Los datos para el script están en un `script` con el tipo `application/json` y el id `comments-data`: una lista, en el orden de la página, de objetos con `author`, `text` y `link`.
4. Un enlace es una dirección completa, `http://` o `https://` con un host. En `POST /comments`, cualquier otra recibe 422, y una vacía significa sin enlace. La página lo muestra en un `a` con la clase `link`.
5. Los comentarios que ya están en la base de datos siguen apareciendo. Un enlace malo entre ellos no se convierte en un `a`.
6. Toda respuesta, también un rechazo, tiene una `Content-Security-Policy` con exactamente `default-src 'none'`, `script-src 'self'`, `form-action 'self'` y `base-uri 'none'`. Puedes añadir otras.
7. Los scripts de la página son archivos de `/static/`, y ningún elemento tiene un atributo como `onclick`. El filtro sigue funcionando.

## Inicio

Ejecuta los dos comandos en la carpeta de la guía, con el entorno de tu Stockgate activo. El primero crea el proyecto al lado de la guía. El segundo lo comprueba tantas veces como quieras, y nunca lo cambia:

```bash
python practice/exercise.py start m09/comments-without-scripts ../comments-without-scripts
python practice/exercise.py check m09/comments-without-scripts ../comments-without-scripts
```

En la carpeta nueva, `python -m app` inicia el servicio en `http://127.0.0.1:8010`, y Ctrl+C lo detiene. Lo que guarda queda en la carpeta `data`. Detén el servicio y borra esa carpeta para empezar de nuevo.

Abre la página y presiona F12, para ver la consola y los elementos. Demuestra cada fallo con un texto inofensivo: `document.title='practice'` cambia el nombre de la pestaña, y eso basta. Prueba un comentario para cada uno de los cuatro lugares y anota cuál funcionó y por qué.

## Qué ve el verificador

El verificador envía comentarios y lee la página como un navegador: elementos, atributos y textos. Compara lo que añade un comentario extraño con lo que añade uno común. También lee la política en tres direcciones.

No ejecuta JavaScript. Entonces no puede ver si tu filtro funciona, ni si tu script escribe la palabra del visitante como HTML. Abre la página, usa el filtro con `<b>`, busca líneas rojas en la consola y compara con la [solución](solution/README.es.md).

## Rúbrica

| Criterio | Falta trabajo | Bien | Muy bien |
|---|---|---|---|
| Cada lugar | Un escape para todo | Texto, atributo, datos y enlace tienen la defensa del lugar | Sabes decir qué pasaría con la defensa de otro lugar |
| Momento | Cambia el comentario al guardarlo | Guarda lo que se escribió y escapa al mostrarlo | También piensa en lo que se guardó antes de la regla |
| Enlaces | Una lista de comienzos malos | Una lista corta de lo que se acepta | La misma función decide cuando llega y cuando se muestra |
| Política | Tiene `'unsafe-inline'`, o la página dejó de funcionar | Estricta, y el filtro funciona | La probaste sola, con una de las otras defensas apagada |

## Extensiones

1. El grupo quiere que las fotos de los visitantes aparezcan en la página, desde cualquier sitio. ¿Qué respondes?
2. Con la política en su lugar, vuelve a poner `safe` en el texto del comentario por un momento. ¿Qué ataques todavía hacen algo?
3. Un enlace aceptado todavía puede llevar a una página falsa. ¿Qué puede hacer el servicio?

---

[Guía](../../docs/localized/README.es.md) · [Solución](solution/README.es.md) · [Anterior: Pedidos solo para su dueño](../orders-only-for-their-owner/README.es.md) · [Siguiente: Servicio de recuperación de contraseña](../password-reset-service/README.es.md)

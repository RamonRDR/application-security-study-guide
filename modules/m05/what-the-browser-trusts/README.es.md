# En qué confía el navegador

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Explicar qué es un origen y qué envía el navegador sin preguntar

## Prerrequisitos

[Revisar el control de acceso](../../m04/reviewing-access-control/README.es.md) y tu carpeta `my-stockgate`, con las correcciones de M04.

## Conceptos

M04 decide qué puede hacer cada persona. Pero el portal nunca ve a una persona. Ve un navegador, y el navegador de Ana tiene otras páginas abiertas al mismo tiempo. Una de ellas puede ser hostil. ¿Qué puede hacerle a Stockgate?

El navegador separa las páginas por **origen**: el esquema, el host y el puerto, juntos. `http://127.0.0.1:8000` y `http://127.0.0.1:9000` son dos orígenes. Una página lee libremente lo que es de su propio origen. No puede leer las respuestas de otro, salvo que el otro lo permita. Esta es la política del mismo origen.

Las cookies usan un grupo mayor, el **[sitio](https://developer.mozilla.org/en-US/docs/Glossary/Site)**: el esquema y el dominio que alguien registró, como `nortefrio.example`. El puerto y el subdominio no cuentan. `SameSite` compara sitios, y no orígenes.

| Una página de otro origen | ¿Puede? |
|---|---|
| Enviar una petición al portal: un enlace, un formulario, una imagen, un script que llama a `fetch` | Sí |
| Hacer que el navegador incluya en ella la cookie de Ana | Depende de `SameSite` y del tipo de petición |
| Leer la respuesta | No, salvo que el portal lo permita |

Lee la primera y la última línea juntas: **la otra página puede actuar sin ver.** Contra el robo de datos, el navegador te ayuda. Para cambiar datos, enviar ya basta. Y nadie le pregunta a Ana: el navegador incluye la cookie por su cuenta.

## Ejemplos

Vas a ser el otro sitio. Crea la carpeta `other-site`, junto a `my-stockgate`. En `my-stockgate`:

```bash
cp -r ../application-security-study-guide/practice/m05/what-the-browser-trusts ../other-site
python -m app
```

En una segunda terminal, también en `my-stockgate`, inicia el otro sitio:

```bash
python -m http.server 9000 --bind 127.0.0.1 --directory ../other-site
```

Esa página tiene un enlace al portal y un botón. La parte importante del botón es una petición, que pide al navegador que incluya las cookies:

```text
fetch("http://127.0.0.1:8000/orders", {credentials: "include"})
```

Inicia sesión en el portal como `ana`, en `http://127.0.0.1:8000`. Después abre el otro sitio por sus dos nombres, `http://127.0.0.1:9000` y `http://localhost:9000`. En cada uno, pulsa el botón, mira la última línea de la terminal del portal y después sigue el enlace.

## Resultados esperados

Lo hicimos en Chromium 159, en Linux:

| El otro sitio | Lo que ve su página | Lo que respondió el portal al botón | El enlace |
|---|---|---|---|
| `127.0.0.1:9000`: otro origen, mismo sitio | `TypeError: Failed to fetch` | 200, con los pedidos de Ana | Abre los pedidos |
| `localhost:9000`: otro origen, otro sitio | `TypeError: Failed to fetch` | 401, porque la cookie no viajó | Abre los pedidos |

La página ve el mismo error dos veces, y el portal vio dos historias distintas. En la primera, reconoció a Ana, hizo el trabajo y envió los pedidos. Solo entonces el navegador se negó a mostrárselos a la página. En la segunda, `SameSite=Lax` retuvo la cookie, pero la dejó ir con el enlace, porque un enlace abre el portal delante de la persona.

## Errores comunes

Leer "Failed to fetch" como "la petición no llegó": mira el servidor antes de decirlo. Tratar dos puertos como dos sitios: las cookies [no separan puertos](https://datatracker.ietf.org/doc/html/rfc6265#section-8.5), así que el otro servidor de tu equipo incluso recibe la cookie del portal. Confiar en todo subdominio: un blog olvidado en `blog.nortefrio.example` es el mismo sitio que el portal. Abrir el portal como `localhost:8000` en este ejercicio: ese es otro host, con otra cookie.

## Seguridad

Los dos servidores escuchan solo en `127.0.0.1`. El segundo muestra todos los archivos de su carpeta, así que no guardes nada más en `other-site` y nunca lo inicies en tu carpeta personal. Detén los dos con Ctrl+C cuando termines.

## Actividad guiada

1. Compara cada dirección con `https://app.nortefrio.example/orders`. ¿Es el mismo origen? ¿Es el mismo sitio? (a) `https://app.nortefrio.example/mail`; (b) `http://app.nortefrio.example/orders`; (c) `https://app.nortefrio.example:8443/`; (d) `https://help.nortefrio.example/`; (e) `https://nortefrio.example.other-site.example/`.
2. Predice qué hacen el botón y el enlace, desde cada uno de los dos nombres, si la cookie tiene `SameSite=Strict`. Después cambia `samesite` en `app/sessions.py`, inicia sesión otra vez y compruébalo. Deshaz el cambio.
3. Una página de otro origen no puede leer los pedidos. Nombra dos cosas que todavía podría causar en el portal de hoy, si Ana o Carla la visitan.

Compara con la [respuesta](../answers/README.es.md#en-qué-confía-el-navegador).

## Resumen

El origen es esquema, host y puerto, y decide quién lee. El sitio es más amplio, y decide cuándo viajan las cookies con `SameSite`. Otra página siempre puede enviar, y el navegador puede incluir la cookie sin preguntar a nadie. Las próximas lecciones cierran, uno por uno, los caminos que quedan.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Siguiente: Scripts en un comentario](../scripts-in-a-comment/README.es.md)

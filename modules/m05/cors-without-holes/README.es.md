# CORS sin agujeros

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Encontrar las configuraciones de CORS que abren datos privados a cualquier sitio

## Prerrequisitos

[Formularios de otro sitio](../forms-from-another-site/README.es.md). Esta lección no enseña cómo funciona un preflight. Para un repaso, mira [CORS](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m05/cors/README.es.md).

## Conceptos

En la primera lección, el navegador se negó a mostrar los pedidos a otro origen. CORS es la forma en que un servidor dice "este origen puede leer". Mucha gente lo conoce como un mensaje rojo en la consola y busca la línea que hace desaparecer el mensaje. Esa línea abre la puerta.

Recuerda dos cosas. CORS nunca añade protección: solo quita una parte de la que el navegador ya da. Y **un servicio que ningún otro origen necesita tiene la configuración más segura: ninguna.** Stockgate es así. Sus páginas vienen del mismo origen, y sus dos socios son programas, que no obedecen a CORS.

Cuando otro origen necesita leer datos privados con una cookie, la respuesta necesita `Access-Control-Allow-Credentials: true` y el origen exacto en `Access-Control-Allow-Origin`. El navegador [rechaza el signo `*`](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS) aquí. Entonces los servicios calculan el origen a partir de la petición, y cometen cuatro errores clásicos:

- **Repetir cualquier origen.** Es el `*` que el navegador rechazó, escrito a mano.
- **Aceptar `null`.** Parece "nadie". Una página abierta desde un archivo, o dentro de un marco cerrado, tiene este origen, y cualquiera puede crear una.
- **Comparar el final del nombre.** Cualquiera puede registrar un nombre que termina con las mismas letras.
- **Comparar el principio.** Tu nombre puede ser el principio del nombre de otra persona.

## Ejemplos

El portal no tiene nada que corregir, así que esta lección tiene un pequeño servicio de precios. En `my-stockgate`:

```bash
cp -r ../application-security-study-guide/practice/m05/cors-without-holes ../cors
cd ../cors
python server.py
```

Abre `http://127.0.0.1:9100` dos veces. La primera visita te da una cookie, y la segunda muestra un precio privado. Ahora inicia el otro sitio en el puerto 9000 como antes, abre `http://127.0.0.1:9000`, pulsa F12 y pide el precio desde su consola:

```text
await (await fetch("http://127.0.0.1:9100/", {credentials: "include"})).text()
```

Después detén el servicio, inícialo con la primera regla de `rules.py` y pide otra vez:

```bash
python server.py A
```

## Resultados esperados

Esto es lo que recibió la página del otro origen en Chromium 159, en Linux:

| Servicio | Resultado en la consola del puerto 9000 |
|---|---|
| Sin CORS | `TypeError: Failed to fetch` |
| Regla A | `{"price": 3500}` |

En los dos casos la terminal del servicio muestra la petición, y el precio se envió. Solo el encabezado decide quién lo lee. Desde `localhost:9000`, la regla A muestra `Load this page again`: el origen también está permitido ahí, pero `SameSite=Lax` dejó la cookie en casa. Muchos servicios necesitan `SameSite=None` para funcionar con otro sitio, y entonces nada más sostiene la puerta.

## Errores comunes

Usar CORS contra CSRF: un formulario se envía sin preguntar nada a CORS. Probar con `curl` y concluir que el servicio está abierto: solo los navegadores aplican esta regla. Creer que `*` siempre está mal: para datos públicos sin cookies, es la respuesta correcta. Está mal para un servicio dentro de la empresa sin inicio de sesión, porque el navegador de un empleado puede alcanzarlo. Olvidar `Vary: Origin` cuando la respuesta depende del origen: un caché da a un origen la respuesta de otro.

## Seguridad

El servicio tiene un precio inventado y escucha en `127.0.0.1`. Los nombres que terminan en `.example` están reservados para textos como este y no pertenecen a nadie. No envíes orígenes inventados a un servicio real para ver qué responde, salvo que tengas permiso para probarlo.

## Actividad guiada

1. Solo `https://app.nortefrio.example` debería leer los precios. Lee las reglas A a D en `rules.py`. Para cada una, escribe un origen de un atacante que acepta, o di que no hay ninguno. Después ejecuta `python try_origins.py`, donde `R` significa que la página puede leer.
2. Escribe `rule_e` y ejecuta el programa otra vez. Solo la primera línea de la columna E puede tener una `R`.
3. Revisa estas dos configuraciones de un servicio FastAPI que usa cookies. ¿Qué orígenes pueden leer sus respuestas privadas? Escribe una mejor.

```python
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True)
app.add_middleware(CORSMiddleware, allow_origin_regex=r"https://.*nortefrio.example", allow_credentials=True)
```

Compara con la [respuesta](../answers/README.es.md#cors-sin-agujeros).

## Resumen

CORS abre, nunca cierra. Si ningún otro origen necesita tu servicio, no envíes nada. Si uno lo necesita, compara el origen entero con una lista corta, nunca `null`, y da credenciales solo a esa lista. Y recuerda que la petición llega de todos modos.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Formularios de otro sitio](../forms-from-another-site/README.es.md) · [Siguiente: Páginas dentro de páginas](../pages-inside-pages/README.es.md)

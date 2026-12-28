# Revisión de un servicio heredado

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Revisar un servicio que no escribiste, informar sus fallos por riesgo y corregir los peores.

**Nivel:** Senior · **Tiempo:** 8-10 horas · **Antes:** [Ordenar por riesgo](../../modules/m01/ordering-by-risk/README.es.md), [Herramientas que leen código](../../modules/m08/tools-that-read-code/README.es.md)

## Contexto

Tres empresas pequeñas comparten salas de reunión, y un servicio se ocupa de las reservas, de los códigos de las puertas y de las facturas. Quien lo escribió se fue la semana pasada. Recibes el código, una página de notas llamada `HANDOVER.md` y una pregunta de la casa: "¿podemos seguir con él, y qué corregimos primero?"

El servicio tiene once archivos y funciona. Tiene más de ocho fallos, de riesgos muy diferentes, y también algo de código que parece mal y está bien. Las notas son honestas, y no todas son ciertas.

Tienes dos días. No alcanza para todo, y la casa lo sabe. El resultado es una revisión que una persona sin código pueda leer, y la corrección de los peores fallos.

## Requisitos

1. Escribe `review.md`, en cualquier idioma, a partir de la plantilla. Cada hallazgo tiene una prueba, quién puede usarlo y qué alcanza, el riesgo con un motivo y una decisión. El más urgente va primero.
2. Una prueba es una petición y su respuesta, o una línea del código cuando una petición no puede mostrarlo. "Lo dice el escáner" no es una prueba.
3. Di qué parece mal y está bien, y por qué, para que la próxima persona no lo "corrija".
4. Di qué queda abierto, con un motivo, una persona que lo acepta y una fecha, y qué no miraste.
5. Corrige todo fallo que permite a alguien actuar como otra persona o con más poder, o leer o cambiar lo que es de otra persona o empresa. El rechazo de algo que existe y es de otra persona es un 404.
6. La tabla de rutas de `HANDOVER.md` está bien y sigue siendo cierta para todos después de tu corrección. Los campos que la página no usa pueden irse.
7. `create_app(folder)` sigue iniciando sin ninguna configuración en el entorno.

## Inicio

Ejecuta los dos comandos en la carpeta de la guía, con el entorno de tu Stockgate activo. El primero crea el proyecto al lado de la guía. El segundo lo comprueba tantas veces como quieras, y nunca lo cambia:

```bash
python practice/exercise.py start m09/inherited-service-review ../inherited-service-review
python practice/exercise.py check m09/inherited-service-review ../inherited-service-review
```

En la carpeta nueva, `python -m app` inicia el servicio en `http://127.0.0.1:8010`, y Ctrl+C lo detiene. Lo que guarda queda en la carpeta `data`. Detén el servicio y borra esa carpeta para empezar de nuevo.

Las personas son `ines` (empresa Serra), `tomas` (empresa Vale) y `rita`, a cargo de la casa. Sus contraseñas de práctica están en `app/database.py`. En otra terminal, con el mismo entorno, abre Python y entra como Ines:

```python
import httpx2
web = httpx2.Client(base_url="http://127.0.0.1:8010")
token = web.post("/login", json={"name": "ines", "password": "lamp near window"}).json()["token"]
web.headers["Authorization"] = "Bearer " + token
print(web.get("/members/me").text)
```

No corrijas nada el primer día. Lee las notas, dibuja quién puede hacer qué y sigue cada ruta desde la petición hasta la base de datos. Anota cada duda y pruébala. Bandit, de [Herramientas que leen código](../../modules/m08/tools-that-read-code/README.es.md), es bienvenido: decide sobre cada una de sus advertencias.

## Qué ve el verificador

El verificador ataca solo los fallos del requisito 5, y después usa el servicio como las tres personas. Sus pruebas empiezan con `test_act`, `test_read` y `test_change`. Te diría lo que no encontraste, así que termina la tabla de tu revisión antes de ejecutarlo y anota lo que añade.

No lee `review.md`: solo busca un `TODO` olvidado. Los fallos menores, el orden y los motivos se juzgan con la rúbrica, mejor por un colega que por ti. La [solución](solution/README.es.md) tiene un ejemplo completo.

## Rúbrica

| Criterio | Falta trabajo | Bien | Muy bien |
|---|---|---|---|
| Hallazgos | Menos de seis, o sin prueba | Ocho o más, cada uno con una prueba que otra persona puede repetir | También lo que las notas dicen mal y lo que hay que preguntar fuera del código |
| Orden | Por tipo, o todo es alto | Por impacto y facilidad, con un motivo en cada línea | Los motivos convencen a una persona que no está de acuerdo |
| Moderación | Informa o reescribe código que está bien | Señala lo que parece mal y está bien | Deja un motivo corto para el próximo lector |
| Corrección | Queda un fallo del requisito 5, o una ruta dejó de funcionar | Todos cerrados, y las rutas funcionan | Cambios pequeños, una causa en cada uno |
| Pendientes | Olvidados o "después" | Cada uno tiene motivo, persona y fecha | Dice qué cambiaría la decisión antes de la fecha |

## Extensiones

1. La casa pregunta: "¿alguno de estos fallos se usó contra nosotros?" ¿Qué puedes responder, y dónde buscas?
2. Puedes añadir una sola comprobación automática a este servicio, para ejecutar en cada cambio. ¿Cuál?

---

[Guía](../../docs/localized/README.es.md) · [Solución](solution/README.es.md) · [Anterior: Receptor de webhook firmado](../signed-webhook-receiver/README.es.md) · [Siguiente: Incidente, de la alerta al informe](../incident-from-alert-to-report/README.es.md)

# Fronteras de confianza

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Marcar dónde pasan los datos de quien no controlas a quien sí controlas

## Prerrequisitos

[Dibujar el flujo de datos](../drawing-the-data-flow/README.es.md), con tus flujos numerados. Si tus números son distintos, usa en esta lección el dibujo de su respuesta.

## Conceptos

El dibujo muestra por dónde viajan los datos. No muestra dónde cambia el peligro. Una frontera de confianza es una línea que añades donde los datos pasan entre quien no controlas y algo que sí controlas. De un lado de la línea, cualquier valor es posible. Del otro, tu código actúa como si el valor fuera bueno.

En cada línea, escribe tres respuestas:

1. **¿Quién está del otro lado y qué lo demuestra?** Una cookie, una clave, nada.
2. **¿Qué entra?** Todo lo que puede llegar, y no solo la forma que esperas.
3. **¿Qué sale y quién lo verá?** Las fronteras funcionan en los dos sentidos.

Dos tipos de frontera pasan desapercibidos, porque ningún cable o firewall los marca:

- **Dentro del proceso.** Ana y Bruno usan el mismo portal y la misma tabla. La frontera entre las dos empresas solo existe si una línea de código las compara.
- **En el tiempo.** La base de datos es tuya, pero el comentario que contiene lo eligió ayer un visitante. Controlas la caja, no todo lo que hay en ella.

## Ejemplos

Mira F6 de cerca. Con el portal en ejecución, inicia sesión como `ana`, abre el pedido 1 y pon esto en "Address of the carrier":

```text
http://127.0.0.1:8000/health
```

Antes de enviarlo, predice: ¿quién hará la petición a `/health`, el navegador de Ana o el portal? Después mira la terminal del portal.

## Resultados esperados

La página muestra la respuesta de `/health`:

```text
{"status":"ok","version":"0.1.0"}
```

La terminal tiene las dos peticiones. Los números después de la dirección cambian cada vez:

```text
INFO:     127.0.0.1:36958 - "GET /health HTTP/1.1" 200 OK
INFO:     127.0.0.1:36946 - "POST /orders/1/tracking HTTP/1.1" 200 OK
```

El portal se hizo la petición a sí mismo, mientras todavía respondía a Ana. En tu equipo, los dos están en el mismo lugar. En un servidor real no: Ana estaría afuera, y el portal abriría para ella una dirección que solo el servidor alcanza. La persona eligió el destino, y la petición salió de tu lado de la línea.

Esta es la fila de F6 en la tabla:

| Flujo | Otro lado, y prueba | Entra | Sale |
|---|---|---|---|
| F6 | Cualquier máquina que la persona escribió. Sin prueba | Cualquier texto, hasta 20.000 bytes, mostrado a la persona | Una petición hecha desde la posición del servidor |

## Errores comunes

Dibujar una línea alrededor de toda la empresa, "adentro es seguro": un empleado curioso y un socio invadido están adentro. Confiar en un socio porque hay un contrato: un contrato no comprueba un mensaje. Creer que un campo oculto o una comprobación en el navegador está de tu lado: todo lo que está en el navegador queda del otro lado.

## Seguridad

Usa solo la dirección de tu propio portal en este ejemplo. Abrir la dirección de otro sistema desde el portal es una petición que hiciste tú, y queda en el registro de su dueño con tu dirección. El módulo M07 corrige esta función.

## Actividad guiada

1. Añade la sección `## Trust boundaries`, con una tabla como la de arriba para F1 a F8. Para la prueba, encuentra la función que la comprueba, o escribe "ninguna".
2. La frontera entre Serra Azul y Vale Verde está dentro del portal. ¿Qué función tiene una línea que la mantiene, y qué función debería tenerla y no la tiene?
3. Hay una puerta que no está en tu dibujo, porque FastAPI crea algunas páginas por su cuenta. Con el portal en ejecución, ejecuta el comando de abajo en otra terminal. No inicia sesión. ¿Quién debería ver esa página en un portal real?

```bash
python -c "import urllib.request as r; print(r.urlopen('http://127.0.0.1:8000/docs').status)"
```

Compara con la [respuesta](../answers/README.es.md#fronteras-de-confianza).

## Resumen

Una frontera es donde tu código empieza a creer en un valor de otra persona. Para cada una, escribe quién está ahí, qué lo demuestra, qué entra y qué sale. Busca las fronteras que ningún cable muestra: entre dos empresas en la misma tabla, y entre ayer y hoy.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Dibujar el flujo de datos](../drawing-the-data-flow/README.es.md) · [Siguiente: Encontrar amenazas con STRIDE](../finding-threats-with-stride/README.es.md)

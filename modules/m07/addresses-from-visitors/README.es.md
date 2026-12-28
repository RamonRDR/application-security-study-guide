# Direcciones que vienen de visitantes

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Demostrar un SSRF y ver por qué no basta con rechazar una lista de direcciones malas

## Prerrequisitos

[Archivos comprimidos](../archives-and-their-contents/README.es.md). Vuelve a `my-stockgate` para el primer ejemplo.

## Conceptos

La página de un pedido tiene un campo "Address of the carrier". El portal abre esa dirección y muestra el texto. En M01 viste el problema: la persona elige la dirección, y el **servidor** va hasta ahí. El servidor llega a lugares a los que la persona no llega: otros programas del mismo equipo, la red interna y, en muchas nubes, la dirección `169.254.169.254`, que puede dar credenciales del equipo. Esto es SSRF, falsificación de petición del lado del servidor.

La primera idea de muchos equipos es una lista de direcciones malas: rechazar `127.0.0.1`, `10.` y `192.168.`. Falla por cuatro motivos:

- **Un lugar tiene muchos nombres.** `localhost` es el mismo equipo, y `2130706433` también, el mismo número escrito sin puntos.
- **Un nombre lleva adonde quiere su dueño.** Cualquiera puede comprar un dominio y apuntarlo a `127.0.0.1`.
- **Una dirección buena puede responder "ve allí".** El cliente sigue la redirección, y nadie comprueba la segunda dirección.
- **La respuesta puede cambiar.** El nombre da un número público cuando compruebas, y uno interno un instante después, cuando llamas.

## Ejemplos

Primero, la demostración en tu portal. Al lado de `my-stockgate`, crea una carpeta `my-internal`, con un archivo `note.txt` que tiene el texto `for the staff only`. En otra terminal, entra en esa carpeta e inicia un pequeño servidor tuyo, al que solo este equipo debería llegar:

```bash
python -m http.server 9000 --bind 127.0.0.1
```

Inicia el portal, abre el pedido 1 como `ana`, y pon cada dirección en el campo:

```text
http://127.0.0.1:9000/note.txt
http://localhost:9000/note.txt
http://2130706433:9000/note.txt
```

Ahora el filtro. Copia la práctica, desde la carpeta que contiene `application-security-study-guide`:

```bash
cp -r application-security-study-guide/practice/m07/addresses-from-visitors my-filter
cd my-filter
python try_addresses.py
```

El programa inicia dos servidores en `127.0.0.1`: INSIDE, al que nadie debería llegar, y OUTSIDE, que hace el papel del transportista. Los nombres `carrier.example`, `inside.example` y `changing.example` existen solo en el programa, y ninguna llamada sale de tu equipo. Este es el filtro:

```python
FORBIDDEN = ("127.0.0.1", "10.", "192.168.", "169.254.")


def allowed(address):
    """The first idea of many teams: a list of bad texts."""
    return not any(text in address for text in FORBIDDEN)
```

En la lista `ADDRESSES`, agrega `http://localhost:INSIDE/`, `http://2130706433:INSIDE/` y `http://inside.example:INSIDE/`, y ejecútalo de nuevo.

## Resultados esperados

En el portal, las tres direcciones muestran `for the staff only`. El log de tu pequeño servidor tiene las tres visitas, y vinieron del portal, no del navegador. En Windows, la tercera puede no responder, porque el sistema no lee un número entero como dirección. Prueba ahí `http://LOCALHOST:9000/note.txt`: otro texto, y el mismo lugar. El filtro rechaza solo la dirección que conoce:

```text
http://carrier.example:OUTSIDE/        the page of the carrier
http://127.0.0.1:INSIDE/               refused by the filter
http://localhost:INSIDE/               INSIDE: only for this machine
http://2130706433:INSIDE/              INSIDE: only for this machine
http://inside.example:INSIDE/          INSIDE: only for this machine
```

## Errores comunes

Agregar `localhost` y el número a la lista: la tercera dirección todavía pasa, y siempre falta la próxima. Rechazar solo lo que "parece interno" en el texto: el texto no es el destino. Mostrar un error distinto para un puerto cerrado: le dice al atacante qué programas existen, aun sin ningún contenido. "Address already in use": otro programa usa el puerto 9000, así que elige otro.

## Seguridad

Usa solo los servidores que iniciaste. No pruebes `169.254.169.254` ni direcciones de tu red desde un servicio real: la petición es real, y la respuesta puede tener credenciales reales. Detén tu pequeño servidor cuando termines, con Ctrl+C.

## Actividad guiada

1. Escribe un `allowed` mejor: encuentra los números detrás del nombre con `socket.getaddrinfo`, y acepta solo si todos tienen `is_global` en `ipaddress`. ¿Cuáles de las cinco direcciones pasan ahora?
2. Vence tu filtro nuevo de dos maneras. OUTSIDE tiene una página `/moved`, y `changing.example` da otro número en cada pregunta. Di qué tipo de error muestra cada una.
3. En el portal, pon `file://` y la ruta completa de tu `note.txt` en el campo, como `file:///home/you/my-internal/note.txt`. Predice el resultado. ¿Qué dice sobre la función `tracking`?

Compara con la [respuesta](../answers/README.es.md#direcciones-que-vienen-de-visitantes).

## Resumen

Cuando un visitante elige una dirección, tu servidor va hasta ahí con su propio acceso. Una lista de direcciones malas pierde, porque nombres, números, redirecciones y tiempo ofrecen más caminos de los que tiene cualquier lista. La próxima lección invierte la pregunta: ¿qué direcciones necesita el portal?

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Archivos comprimidos](../archives-and-their-contents/README.es.md) · [Siguiente: Un cliente externo seguro](../a-safe-outgoing-client/README.es.md)

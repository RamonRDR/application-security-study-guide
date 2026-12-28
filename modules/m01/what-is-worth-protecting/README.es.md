# Qué vale la pena proteger

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Enumerar lo que protege el portal y cuánto costaría cada pérdida

## Prerrequisitos

[Demostrar, corregir y comprobar](../../m00/prove-fix-and-check/README.es.md), con tu carpeta `my-stockgate`.

## Conceptos

En M00 tenías una lista de fallos. Un sistema real viene sin ella. Antes de buscar fallos, necesitas saber qué dolería, quién lo intentaría y por dónde entraría. Este trabajo se llama modelado de amenazas y responde a [cuatro preguntas](https://github.com/adamshostack/4QuestionFrame/blob/main/README.md) propuestas por Adam Shostack: ¿en qué estamos trabajando?, ¿qué puede salir mal?, ¿qué vamos a hacer al respecto? y ¿hicimos un buen trabajo?

Escribirás las respuestas en un archivo, `threat-model.md`, con una sección para cada lección. El portal no cambia en este módulo. **Deja `flaws.json` y `attacks.py` cerrados hasta la última lección**, donde vas a comparar. El código todavía tiene las marcas `PLANTED FLAW`. Cuando encuentres una, no la copies: escribe lo que hace el portal, con tus palabras.

Empieza por los activos. Un activo es algo que le haría falta a la empresa o a una persona. Puede ser un dato, pero también una función que debe funcionar o una creencia que debe ser cierta, como "un precio aprobado realmente se aprobó". Para cada activo, pregunta por tres pérdidas:

- **Leer:** ¿qué pasa si lo lee la persona equivocada? Es una pérdida de confidencialidad.
- **Cambiar:** ¿qué pasa si lo cambia la persona equivocada? Es una pérdida de integridad.
- **Detener:** ¿qué pasa si desaparece o no responde? Es una pérdida de disponibilidad.

Escribe quién sale perjudicado y cómo. "Sería malo" no ayuda a nadie a elegir. Y no inventes una cantidad de dinero que nadie midió.

## Ejemplos

Un buen comienzo es lo que guarda el sistema. Ejecuta el portal una vez, para que exista la carpeta `data`, y pregunta a la base de datos cuáles son sus tablas:

```bash
python -m sqlite3 data/stockgate.db "SELECT name FROM sqlite_master WHERE type = 'table'"
python -m sqlite3 data/stockgate.db "SELECT * FROM orders"
```

## Resultados esperados

Con los datos nuevos, la respuesta es:

```text
('people',)
('sessions',)
('reset_codes',)
('mail',)
('orders',)
('comments',)
(1, 'Serra Azul', 'Paper boxes', 12000, 'approved')
(2, 'Serra Azul', 'Packing tape', 3500, 'open')
(3, 'Vale Verde', 'Wooden pallets', 48000, 'approved')
(4, 'Vale Verde', 'Labels', 1900, 'open')
```

Una fila de `orders` ya contiene dos activos, porque el precio y la aprobación se pierden de formas distintas:

| Activo | Si lo lee la persona equivocada | Si lo cambia la persona equivocada | Si se detiene |
|---|---|---|---|
| Precios de cada empresa | Un competidor ofrece un poco menos y gana el próximo pedido | Nortefrio paga un importe equivocado | La gente pide los precios por teléfono. Lento, pero posible |
| Aprobación de un pedido | Poco: el proveedor ya la conoce | Se compra algo que nadie aprobó | Los pedidos nuevos esperan |

La peor columna no es la misma en las dos filas. Por eso se pregunta tres veces.

## Errores comunes

Enumerar tecnología: "el servidor" y "la base de datos" son lugares, y lo que importa es lo que guardan. Enumerar solo datos: un portal cerrado el día de las entregas también causa daño. Escribir "alto" en todas las celdas: así la tabla no elige nada. Olvidar a las personas: el teléfono es de Ana, no de Nortefrio.

## Seguridad

Un modelo de amenazas dice dónde es débil un sistema. Para un sistema real, guárdalo donde solo el equipo pueda leerlo y nunca pongas datos reales en los ejemplos. El tuyo trata de un portal ficticio, así que puedes mostrarlo a cualquiera.

## Actividad guiada

1. Crea `my-stockgate/threat-model.md` con este comienzo y copia la tabla con sus dos filas:

```markdown
# Threat model of Stockgate

Version of the portal: 0.1, with two fixes

## Assets
```

2. Usa el portal como `ana` y como `carla`, abre todas las páginas y mira las otras tablas. Añade al menos cuatro activos, con las tres pérdidas de cada uno. Uno de ellos no debe estar en una tabla de la base de datos.
3. Marca en negrita la peor celda de cada fila. Después elige el activo que protegerías primero y escribe el motivo en una frase.

Compara con la [respuesta](../answers/README.es.md#qué-vale-la-pena-proteger).

## Resumen

Un activo es lo que alguien echaría de menos: un dato, una función o algo que debe ser cierto. Pregunta qué se pierde cuando la persona equivocada lo lee, lo cambia o lo detiene, y di quién sale perjudicado. La peor respuesta muestra qué tipo de protección necesita el activo.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Siguiente: Quién atacaría](../who-would-attack/README.es.md)

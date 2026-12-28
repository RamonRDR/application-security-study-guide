# Encontrar amenazas con STRIDE

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Hacer las seis preguntas de STRIDE en cada frontera y anotar las amenazas

## Prerrequisitos

[Fronteras de confianza](../trust-boundaries/README.es.md), con la tabla de las fronteras. Como lectura opcional, hay una [lista de riesgos comunes de una API](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m05/api-security-risks/README.es.md).

## Conceptos

"¿Qué puede salir mal aquí?" es una pregunta demasiado abierta, y la gente responde con el último ataque sobre el que leyó. STRIDE es una lista de seis preguntas creada en Microsoft, que [la describe aquí](https://learn.microsoft.com/azure/security/develop/threat-modeling-tool-threats). Cada letra es algo que puede salir mal, y cada una rompe algo que quieres que sea cierto:

| Letra | Pregunta en la frontera | Qué rompe |
|---|---|---|
| **S**poofing (suplantación) | ¿Alguien puede hacerse pasar por otra persona o sistema? | Sabemos quién es |
| **T**ampering (alteración) | ¿Alguien puede cambiar lo que no debería? | El dato es correcto |
| **R**epudiation (repudio) | ¿Alguien puede hacer algo y negarlo después? | Podemos mostrar lo que pasó |
| **I**nformation disclosure (filtración) | ¿Alguien puede leer lo que no debería? | Solo lo leen las personas correctas |
| **D**enial of service (interrupción) | ¿Alguien puede detener el servicio para los demás? | Funciona cuando lo necesitamos |
| **E**levation of privilege (aumento de privilegios) | ¿Alguien puede hacer más de lo que permite su rol? | Cada uno hace solo su parte |

Toma una frontera, haz las seis preguntas y pasa a la siguiente. Escribe cada amenaza en una frase con un atacante, una acción y un activo, y ponle un número. "Inyección de SQL" no es una amenaza: es una forma de hacer algo. "Un proveedor lee los precios de un competidor" es una amenaza, y sigue siendo cierta aunque todavía no sepas la forma.

Una amenaza puede encajar en dos letras. No discutas cuál es la correcta. Las letras sirven para que preguntes, no para organizar un archivo.

## Ejemplos

Haz las seis preguntas en F5, donde el transportista envía el aviso de una entrega. Esta es la función completa, sin la marca. Intenta responder antes de leer la tabla:

```python
@router.post("/webhooks/deliveries")
def delivery(db: Database, notice: Delivery) -> dict[str, str]:
    """The carrier calls this address when a delivery changes."""
    db.execute("UPDATE orders SET status = ? WHERE id = ?", (notice.status, notice.order))
    return {"status": "received"}
```

## Resultados esperados

| Letra | Respuesta en F5 |
|---|---|
| S | **T1.** Cualquiera envía un aviso como si fuera el transportista, y un pedido que nunca salió parece entregado |
| T | El transportista real marca el pedido equivocado, incluso uno que todavía está `open` y que nadie aprobó. Una nota junto a T1 |
| R | El transportista dice "nunca enviamos ese aviso", y el portal no guardó nada para responder. Otra nota |
| I | Ninguna encontrada. La respuesta es igual para un pedido que existe y para uno que no existe |
| D | Muchos avisos al mismo tiempo ponen lento el portal. Es posible en cualquier entrada, así que escríbelo una vez, para todo el portal |
| E | Una persona sin iniciar sesión cambia el estado de un pedido, lo que ni un proveedor puede hacer. Lo mismo que T1 |

Seis preguntas dieron una amenaza fuerte, algunas notas y un "ninguna encontrada" honesto. Eso es normal, y vale la pena escribir el "ninguna encontrada", porque muestra que alguien preguntó.

## Errores comunes

Llenar seis celdas a la fuerza: una amenaza débil esconde una fuerte. Escribir la corrección en lugar de la amenaza, como "no hay firma": la amenaza es lo que alguien hace sin ella. Detenerse a probar cada idea: primero escribe, después prueba. Preguntar solo por el visitante: en F6, quien sale es el propio portal.

## Seguridad

Esta lección es solo pensar y escribir. Puedes hacerlo para un sistema en el que trabajas, en papel y con tu equipo. Probar si una amenaza es real es otra etapa, y necesita el permiso del dueño.

## Actividad guiada

1. Añade la sección `## Threats`, con T1. Haz las seis preguntas en F2, el proveedor. Es la frontera con más movimiento, así que espera al menos una amenaza para casi todas las letras.
2. Haz lo mismo en F6, la dirección de seguimiento.
3. Encuentra la amenaza más fuerte de F1 y la más fuerte de F4, pensando en los atacantes de tu tabla.

Hazlo sin abrir los ataques de la guía. Compara con la [respuesta](../answers/README.es.md#encontrar-amenazas-con-stride).

## Resumen

STRIDE son seis preguntas que haces en cada frontera: fingir, cambiar, negar, leer, detener, hacer más. Escribe cada amenaza con un atacante, una acción y un activo, y ponle un número. "Ninguna encontrada" también es una respuesta.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Fronteras de confianza](../trust-boundaries/README.es.md) · [Siguiente: Ordenar por riesgo](../ordering-by-risk/README.es.md)

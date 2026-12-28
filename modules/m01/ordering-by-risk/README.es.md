# Ordenar por riesgo

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Ordenar las amenazas por impacto y facilidad de ataque, con el motivo por escrito

## Prerrequisitos

[Encontrar amenazas con STRIDE](../finding-threats-with-stride/README.es.md), con tu lista de amenazas. Las tablas usan los números T1 a T12 de su respuesta. Como lectura opcional: [elegir pruebas por riesgo](https://github.com/RamonRDR/software-testing-study-guide/blob/v1.0.0/modules/m08/risk-based-strategy/README.es.md).

## Conceptos

Tienes doce amenazas y una semana. Algo tendrá que esperar, y si nadie elige, elige quien habla más fuerte. Da a cada amenaza dos niveles, alto, medio o bajo, y escribe el motivo junto a cada uno.

- **Impacto.** Mira tu tabla de activos: ¿qué celda se pierde, para cuántas empresas, y se puede deshacer? Un portal que se detuvo puede volver a arrancar. Un precio que un competidor leyó ya no es secreto.
- **Facilidad.** Mira tu tabla de atacantes: ¿qué necesitan que todavía no tienen? Cuenta hechos: una cuenta, una herramienta especial, un secreto, la ayuda de otra persona, suerte.

El motivo vale más que el nivel. "Alto" no se puede discutir. "Alto, porque solo necesita una cuenta y un campo extra" se puede comprobar, y alguien que sabe más puede corregirlo. Por la misma razón, no multipliques puntos hasta obtener un número con decimales: parece medido y sigue siendo tu opinión.

Después elige una de [cuatro decisiones](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) para cada amenaza:

| Decisión | Qué significa | Su costo |
|---|---|---|
| Reducir | Hacerla más difícil o menos dañina, con un cambio en el sistema | Trabajo ahora y cuidado después |
| Evitar | Quitar la función que trae la amenaza | Alguien pierde la función |
| Transferir | Dar la tarea a otra empresa, con un contrato | Sigues respondiendo ante tus clientes |
| Aceptar | No hacer nada, a propósito | Puede ocurrir. Alguien firma, y hay una fecha para volver a mirar |

Aceptar es una decisión del dueño del negocio, y no de quien programa y no tiene tiempo. Olvidar no es aceptar.

## Ejemplos

Tres amenazas de la lista:

| Amenaza | Impacto | Facilidad | Decisión |
|---|---|---|---|
| T5, se convierte en empleado | Alto: los precios y documentos de todas las empresas | Alta: una cuenta y un campo extra | Reducir, primero |
| T9, llena el disco | Medio: el portal se detiene por horas, y no se lee ni se cambia ningún dato | Alta: una cuenta y archivos grandes | Reducir, después de las que exponen datos |
| T11, páginas lentas | Bajo: los demás esperan algunos segundos | Media: una cuenta, una página lenta y muchas peticiones juntas | Aceptar por seis meses, con la firma de la dirección de Nortefrio |

Ahora llega un dato nuevo: el último día de cada mes, todos los proveedores deben enviar una factura por el portal antes de las 18:00, o el pago espera un mes más. ¿Qué fila cambia?

## Resultados esperados

T9 sube a impacto alto: un proveedor que llena el disco ese día retrasa el pago de todos los demás. T11 también merece otra mirada, porque "algunos segundos" en un día tranquilo no es lo mismo que en la última hora. El portal no cambió. Cambió el negocio, y como los motivos estaban escritos, es fácil ver cuál dejó de ser cierto.

## Errores comunes

Todo es alto: compara las filas de dos en dos y pregunta "si solo pudiera corregir una, ¿cuál sería?". Dar una facilidad baja porque "a nadie se le ocurriría": el atacante tiene tiempo y las mismas páginas que tú. Decidir por tu cuenta lo que acepta el negocio. Bajar un riesgo porque su corrección es difícil: el tamaño de la corrección es otro dato, así que escríbelo en otra columna.

## Seguridad

Para saber si un ataque es fácil, razona a partir del código o pruébalo en tu propia copia con la demostración más pequeña. Nunca midas la facilidad en un sistema en uso: llenar un disco para ver si se llena es el ataque mismo.

## Actividad guiada

1. Añade la sección `## Risks`, con impacto, facilidad, motivos y decisión para todas tus amenazas, o para T1 a T12.
2. Escribe las tres primeras en orden, con una frase para cada par: por qué la primera va antes de la segunda, y la segunda antes de la tercera.
3. Para T10, escribe qué serían "reducir", "evitar" y "aceptar" en la práctica. ¿Cuál defenderías?

Compara con la [respuesta](../answers/README.es.md#ordenar-por-riesgo).

## Resumen

Ordena por impacto y facilidad, en tres niveles, con el motivo junto a cada uno. Después decide: reducir, evitar, transferir o aceptar. Un motivo escrito se puede comprobar y corregir, y muestra qué fila cambiar cuando cambia el negocio.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Encontrar amenazas con STRIDE](../finding-threats-with-stride/README.es.md) · [Siguiente: Requisitos de seguridad](../security-requirements/README.es.md)

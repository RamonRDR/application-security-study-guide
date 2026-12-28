# Quién atacaría

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Describir posibles atacantes por lo que quieren y lo que ya pueden hacer

## Prerrequisitos

[Qué vale la pena proteger](../what-is-worth-protecting/README.es.md), con la sección "Assets" en `threat-model.md`.

## Conceptos

"Un hacker" no es una respuesta útil a "¿quién atacaría?". No dice qué quiere la persona ni desde dónde parte, así que cualquier defensa parece buena. Describe a cada atacante con tres datos:

1. **Qué quiere.** Por lo general, uno de tus activos, o dinero, o una máquina para usarla en otra cosa.
2. **Qué ya puede hacer.** Una cuenta, una clave, conocimiento del sistema, un lugar en la misma red.
3. **Qué lo haría desistir.** El tiempo, el costo o la posibilidad de ser descubierto.

El segundo dato es el que más cambia las cosas. Un mejor inicio de sesión detiene a un desconocido y no hace nada contra un proveedor que ya tiene su cuenta. Para esa persona, la puerta está abierta a propósito, y la defensa tiene que estar adentro.

Anota también los límites. Una empresa pequeña no planifica su portal contra el servicio secreto de un país, y decirlo es parte del modelo.

## Ejemplos

Dos atacantes de Stockgate:

| Atacante | Quiere | Ya puede | Desiste cuando |
|---|---|---|---|
| Un proveedor que compite | Los precios de la otra empresa y una mejor posición para sus propios pedidos | Iniciar sesión y enviar cualquier dirección y cualquier campo, no solo lo que muestra la página | Ser descubierto le costaría el contrato |
| Un desconocido con una herramienta automática | Cualquier cuenta o cualquier máquina. Nunca oyó hablar de Nortefrio | Llegar a las páginas sin iniciar sesión, miles de veces, con listas de contraseñas comunes | El siguiente objetivo es más fácil |

Decide antes de seguir: el portal no guarda ningún registro que una a una persona con los pedidos que abrió. ¿A cuál de los dos ayuda más?

## Resultados esperados

Ayuda al proveedor. La última columna dice que esa persona teme ser descubierta, y sin registro no hay nada que temer. Al desconocido no le importa, porque nadie sabe quién es, con o sin registro. Lo que molesta al desconocido es un límite de intentos.

Así, la descripción ya señala dos defensas distintas, antes de que alguien leyera una línea de código.

## Errores comunes

Describir a una persona real, como "Bruno es deshonesto": describe una posición, "un proveedor que compite", porque el siguiente tendrá otro nombre. Contar solo a los de afuera: muchas pérdidas empiezan con una cuenta válida. Dar todos los poderes a un atacante: así ninguna defensa tiene sentido. Olvidar los errores: un empleado cansado que envía el archivo equivocado no quiere nada, y la pérdida es la misma.

## Seguridad

Modelar a alguien de adentro no es una acusación. En un equipo real, escribe posiciones y nunca nombres, y explícalo antes de mostrar la tabla. No investigues ni pongas a prueba a un colega: eso necesita el permiso que estudiaste en [Permiso y límites](../../m00/permission-and-limits/README.es.md), y a más personas además de ti.

## Actividad guiada

1. Añade la sección `## Attackers` con las dos filas de arriba y tres más: un exempleado, un empleado curioso y un socio cuyo sistema fue invadido (el transportista o el sistema de contabilidad). Para completar "ya puede", mira lo que ve `carla` y lee `app/partners.py`.
2. Un colega propone una sola mejora para el próximo mes: un segundo paso en el inicio de sesión, con un código del teléfono. Para cada uno de los cinco, di si ayuda y por qué.
3. Escribe un atacante que este modelo no va a considerar, con el motivo.

Compara con la [respuesta](../answers/README.es.md#quién-atacaría).

## Resumen

Describe a un atacante por lo que quiere, por lo que ya puede hacer y por lo que lo hace desistir. Quien ya está adentro pide defensas distintas de quien está afuera. Anota también a quién decidiste no considerar.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Qué vale la pena proteger](../what-is-worth-protecting/README.es.md) · [Siguiente: Dibujar el flujo de datos](../drawing-the-data-flow/README.es.md)

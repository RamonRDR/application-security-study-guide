# Permiso y límites

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Decidir qué puedes probar, con el permiso de quién y dónde parar

## Prerrequisitos

[Qué es la seguridad de aplicaciones](../what-is-application-security/README.es.md).

## Conceptos

Probar la seguridad de un sistema es la misma acción que atacarlo. Lo que marca la diferencia es el permiso. En muchos países, entrar en un sistema sin él puede ser un delito, aunque nada se haya dañado y aunque la intención fuera ayudar. Esta lección no es asesoría legal: la ley cambia de un lugar a otro, y una duda real es una pregunta para un abogado.

Un permiso que puedes usar responde a cinco preguntas, por escrito:

1. **¿Quién** lo da? Solo puede darlo el dueño del sistema. Tu jefe puede no ser el dueño del servidor de un proveedor.
2. **¿Qué** se puede probar? Direcciones, cuentas y entornos. Lo que no está en la lista queda fuera.
3. **¿Cómo**? Por ejemplo: ningún intento de tumbar el servicio, ningún mensaje a personas reales.
4. **¿Cuándo** empieza y termina?
5. **¿A quién** avisas, y cómo, cuando encuentras algo?

Algunas empresas publican estas respuestas para todos, en una página llamada política de divulgación de vulnerabilidades o en un programa de recompensas. Otras publican un archivo llamado `security.txt`, que dice cómo contactarlas. El archivo por sí solo no es un permiso: [su estándar](https://datatracker.ietf.org/doc/html/rfc9116) lo dice, en la sección "No Implied Permission for Testing". Lee la política y quédate dentro de ella.

El permiso también tiene un final dentro de la prueba. Detente cuando hayas demostrado el fallo. Un pedido de otra empresa demuestra que la puerta está abierta. Los otros diez mil no demuestran nada más y son datos de personas reales en tus manos.

## Ejemplos

Ana compra en una tienda en línea. La dirección de su recibo termina en `/receipts/8120`. Se pregunta qué pasa con 8121.

| Lo que hace Ana | ¿Dentro del límite? |
|---|---|
| Abre otra vez su propio recibo | Sí. Es suyo, y es el uso normal de la tienda |
| Cambia el número a 8121 "solo para ver" | No. Nadie permitió la prueba, y el recibo es de otra persona |
| Cuenta a la tienda lo que le preocupa, sin probar | Sí. Describe la dirección y deja que el dueño lo compruebe |
| Instala una copia del mismo programa en su equipo y la prueba | Sí, si la licencia del programa lo permite. La copia es suya |

## Resultados esperados

Observa que la segunda línea es el ataque más pequeño posible: un dígito en una dirección, sin ninguna herramienta. El tamaño de la acción no decide. Deciden quién es el dueño del sistema y qué permitió.

En esta guía las cinco respuestas están listas. Tú eres el dueño, el objetivo es Stockgate, el lugar es `127.0.0.1`, el plazo es ahora, y a quien se avisa es a ti.

## Errores comunes

"Mi intención era buena": el dueño solo ve a una persona desconocida en los registros. "Es el sitio de mi empresa": comprueba quién puede autorizar y pídelo por escrito. "Está en la nube, y yo la pago": el proveedor también tiene reglas para las pruebas. "Pediré permiso cuando encuentre algo": entonces la prueba sin permiso ya ocurrió.

## Seguridad

Si ya tienes delante algo que no deberías ver, detente, no lo copies, no lo compartas y no busques más. Anota la hora y lo que hiciste, y avisa al dueño por el contacto que publica. No pidas dinero a cambio de los detalles.

## Actividad guiada

Para cada situación, responde: ¿puedes seguir? Si no, ¿qué falta?

1. Un amigo dice: "intenta entrar en mi sitio nuevo". El sitio usa un servicio de tienda en línea que tu amigo alquila.
2. Una empresa tiene una política pública que permite pruebas en `shop.example`. Encontraste una dirección interesante en `mail.example`, de la misma empresa.
3. Tienes un permiso por escrito para el entorno de pruebas, hasta el viernes. El viernes demostraste que un proveedor puede leer un pedido de otro. Sería fácil escribir un bucle que los guarde todos, para el informe.
4. Quieres ejecutar los ataques de esta guía contra tu propia copia de Stockgate, en tu equipo.

Después, escribe el permiso que tu amigo de la primera situación tendría que dar, con las cinco respuestas. Compara con la [respuesta](../answers/README.es.md#permiso-y-límites).

## Resumen

El permiso viene del dueño, por escrito, antes de la prueba, y dice qué, cómo, cuándo y a quién avisar. Sin él, no pruebes: avisa. Con él, demuestra el fallo con lo mínimo posible y detente.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Qué es la seguridad de aplicaciones](../what-is-application-security/README.es.md) · [Siguiente: El portal Stockgate](../the-stockgate-portal/README.es.md)

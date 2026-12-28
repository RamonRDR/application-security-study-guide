# Quiz Senior: respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Pregunta 1

**Respuesta:** D. No usar la clave, anotar dónde está y llamar al contacto del permiso

La clave ya es un hallazgo de la tienda, que la publicó. El panel es de otra empresa, así que incluso un solo login es una prueba sin permiso, y el dueño vería entrar a una persona desconocida. El contacto del cliente puede cambiar la clave hoy y hablar con su proveedor. Dos semanas en un cajón dejan la clave funcionando para la siguiente persona que lea el script. Escribir a la empresa de envíos sin el cliente pasa por encima de quien tiene el contrato.

**Lecciones:** [Permiso y límites](../../../modules/m00/permission-and-limits/README.es.md)

## Pregunta 2

**Respuesta:** B. Un empleado ordena una transferencia, y el registro dice que fue el cliente

Hasta hoy, una acción en una cuenta venía del dueño o de un ladrón con la contraseña. Ahora hay una tercera persona que actúa con la sesión del cliente, y el registro no las separa. Entonces el modelo necesita requisitos nuevos: la función solo muestra y nunca cambia, cada uso tiene un motivo, y el registro guarda los dos nombres. Las otras tres amenazas son reales y ya estaban en el modelo antes de esta función.

**Lecciones:** [Mantener el modelo al día](../../../modules/m01/keeping-the-model-alive/README.es.md), [Encontrar amenazas con STRIDE](../../../modules/m01/finding-threats-with-stride/README.es.md)

## Pregunta 3

**Respuesta:** Falso

Alguien acepta un riesgo por los hechos que se escribieron a su lado. Aquí el motivo era "solo diez empleados llegan a ella", y en marzo eso dejó de ser cierto. El fallo es el mismo, la facilidad cambió, y nadie firmó el riesgo nuevo. La fecha es el último día para volver a mirar, y no el único. Por eso el motivo vale más que el nivel: dice qué cambio vuelve a abrir la pregunta.

**Lecciones:** [Ordenar por riesgo](../../../modules/m01/ordering-by-risk/README.es.md)

## Pregunta 4

**Respuesta:** `refused admin`

La comprobación mira un texto, y el foro guarda otro. La letra ancha no es la común, así que el nombre no está en la lista y pasa. Después, `normalize` con `NFKC` la convierte en la letra común, y se crea el nombre reservado. El orden estaba mal: lleva primero el texto a su forma final, comprueba exactamente esa forma y no lo cambies más. Una columna con `UNIQUE` en la forma final es una segunda defensa.

**Lecciones:** [Validar en la frontera](../../../modules/m02/validating-at-the-border/README.es.md)

## Pregunta 5

**Respuesta:** C. Tokens de pocos minutos, y una consulta a la cuenta antes de cada nuevo

Un token firmado repite lo que era cierto cuando se hizo, y nadie puede hacerlo volver. Con una vida corta, la verdad vieja dura minutos, y el servidor de login mira la cuenta cada vez que entrega otro token. El costo es que quedan algunos minutos y que el servidor de login se necesita todo el día. Una clave más larga protege la firma, que aquí nunca fue falsa. Una fecha escrita antes no conoce el futuro, y una copia del token no obedece una orden al navegador.

**Lecciones:** [Errores comunes con JWT](../../../modules/m03/mistakes-with-jwt/README.es.md)

## Pregunta 6

**Respuesta:** A. Que la persona también es editora del proyecto que recibe la tarea

La acción toca dos proyectos, y la función pregunta por uno. El número del destino viene del cuerpo, así que un editor de cualquier proyecto pequeño puede poner tareas en el proyecto de otro equipo. Siempre que una petición nombra dos registros, cada uno necesita su propia pregunta. Exigir el autor rechazaría a editores honestos. Un número aleatorio es más difícil de adivinar y sigue sin dar permiso. Y el título se escapa cuando una página lo muestra, no aquí.

**Lecciones:** [Revisar el control de acceso](../../../modules/m04/reviewing-access-control/README.es.md), [El pedido de otra persona](../../../modules/m04/the-order-of-someone-else/README.es.md)

## Pregunta 7

**Respuesta:** `/reports/ /salaries`

Hay un solo lugar para decidir, y su valor por defecto es sí: `not rule` es verdadero para toda dirección que nadie escribió en la tabla. Entonces la página que alguien olvidó está abierta, y también `/reports/`, la página protegida con otra escritura. Una regla vacía debería rechazar. La tabla también debería usar la ruta que eligió el framework, y no el texto que envió el visitante. Así, una línea olvidada la nota la primera persona honesta, y no un atacante.

**Lecciones:** [Un solo lugar para decidir](../../../modules/m04/one-place-to-decide/README.es.md), [Fallar de forma segura](../../../modules/m07/failing-safely/README.es.md)

## Pregunta 8

**Respuesta:** B. Un comentario ahora puede traer el nonce correcto, y su script corre para los demás

Un nonce funciona porque nadie lo conoce antes de que se escriba la página. En la caché, es aleatorio una vez y después público por una hora: cualquiera abre la página, copia el valor y lo escribe en un comentario, y el navegador acepta ese script. Su longitud no importa cuando se puede leer. Los navegadores no recuerdan los nonces del pasado, así que nada deja de funcionar y nadie recibe un aviso. Créalo en cada respuesta, o permite el script como archivo con `script-src 'self'`.

**Lecciones:** [Política de contenido (CSP)](../../../modules/m05/content-security-policy/README.es.md)

## Pregunta 9

**Respuesta:** D. Alguien se lleva a casa un disco viejo del servidor que fue a la basura

El cifrado responde "¿quién puede leer el disco cuando está lejos de la máquina?". Mientras el servidor corre, la base de datos lee datos abiertos y los entrega a quien pide a través de ella: una consulta que un visitante cambió, o un empleado con login. Una copia que hace la aplicación se escribe después de abrir los datos, así que necesita su propio cifrado. La protección vale la pena y no reemplaza a ninguna de las otras.

**Lecciones:** [Hash, firma o cifrado](../../../modules/m06/choosing-the-right-tool/README.es.md)

## Pregunta 10

**Respuesta:** `wait pay`

Toda comparación de tamaño con `NaN` es falsa. La función pregunta "¿es demasiado grande?", recibe un no y lo trata como permiso. La regla se escribió al revés: enumera lo que detiene el pago, así que un valor que nadie imaginó pasa. Haz la pregunta positiva, `0 < amount <= 500`, y `NaN` espera junto con los valores negativos. Mejor todavía, rechaza en el borde todo lo que no sea un número entero de centavos.

**Lecciones:** [Fallar de forma segura](../../../modules/m07/failing-safely/README.es.md), [Validar en la frontera](../../../modules/m02/validating-at-the-border/README.es.md)

## Pregunta 11

**Respuesta:** C. Leer el ancho y el alto, y rechazar antes de abrir los píxeles

El tamaño del archivo es lo que llega, y la memoria depende de lo que sale: 900 millones de píxeles, con 4 bytes cada uno, son 3,6 GB. El ancho y el alto están en los primeros bytes de un PNG, así que el servicio puede multiplicarlos y rechazar antes de la parte cara. Un límite de 1 MB deja pasar la misma imagen. El archivo es un PNG de verdad, así que sus primeros bytes son correctos. Y reiniciar rápido le da al atacante un botón que detiene el servicio una y otra vez.

**Lecciones:** [Archivos comprimidos](../../../modules/m07/archives-and-their-contents/README.es.md), [Límites para el trabajo costoso](../../../modules/m07/limits-on-expensive-work/README.es.md)

## Pregunta 12

**Respuesta:** A. En los últimos 30 días no vimos ningún acceso. De los 45 días anteriores no tenemos log y no podemos decirlo

Separa lo que se comprobó de lo que nadie puede saber: 30 días con log y 45 sin él. El cliente puede entonces decidir, por ejemplo, cambiar una contraseña. "No se leyó nada" convierte la falta de log en una prueba y se cae cuando alguien encuentra una copia de los datos. "Se leyó todo" también es una afirmación sin prueba. El silencio hasta una respuesta final no ayuda, porque el log de esos 45 días nunca volverá. Antes de enviarla, quien responde por esto en la empresa lee el texto.

**Lecciones:** [Responder a un incidente](../../../modules/m08/responding-to-an-incident/README.es.md), [Eventos que merecen una alerta](../../../modules/m08/events-worth-an-alert/README.es.md)

---

[Guía](../../../docs/localized/README.es.md) · [Volver a los enunciados](../../../quizzes/senior/README.es.md)

# Quiz Mid-level: respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Pregunta 1

**Respuesta:** B. El dueño abre una factura, recibe 200 y encuentra en ella el total correcto

Una función que rechaza a todos pasa cualquier prueba de ataque, así que más ataques también quedarían en verde: otros clientes, otros números y visitantes sin sesión esperan todos un rechazo. Solo una prueba del uso normal falla cuando la reparación cierra demasiado. Por eso una reparación necesita los dos lados, y la prueba honesta también debe mirar el contenido, y no solo el 200.

**Lecciones:** [Demostrar, corregir y comprobar](../../../modules/m00/prove-fix-and-check/README.es.md)

## Pregunta 2

**Respuesta:** D. Guardar quién lo marcó, cuándo y desde dónde, en un registro que no puedan editar

El problema es la R de STRIDE: alguien hace algo, o no lo hace, y después nadie puede mostrar qué pasó. Solo un registro de la acción responde a eso, y vale poco si la persona puede editarlo. El cifrado trata de quién lee la tabla. Un segundo factor dificulta entrar como el repartidor, y sigue sin dejar rastro del botón. Esconder el botón cambia la página, y cualquier programa puede enviar la petición.

**Lecciones:** [Encontrar amenazas con STRIDE](../../../modules/m01/finding-threats-with-stride/README.es.md)

## Pregunta 3

**Respuesta:** A. El primero y el segundo, porque `$` permite un salto de línea al final

En Python, `$` vale al final del texto y también justo antes de un salto de línea que lo termina. Entonces el segundo nombre pasa con su salto de línea y puede empezar una línea nueva en el log. `fullmatch` pide el texto completo y lo rechaza. El tercer nombre se detiene en el espacio: `match` empieza al inicio del texto, y aquí la expresión también pide el final.

**Lecciones:** [Validar en la frontera](../../../modules/m02/validating-at-the-border/README.es.md)

## Pregunta 4

**Respuesta:** C. En el informe: el nombre guardado sigue siendo un texto que eligió un visitante

Un parámetro no limpia un texto. Lo lleva a la tabla exactamente como fue escrito, y eso es correcto. Por la noche, el mismo texto se une a un comando, y una comilla dentro del nombre se vuelve SQL. La base de datos es solo un lugar donde esperó el texto del visitante. Un nombre con comilla es honesto, así que el formulario no debe rechazarlo. El informe también necesita un parámetro, y no importa que nadie esté conectado a esa hora.

**Lecciones:** [Inyección de SQL en el portal](../../../modules/m02/sql-injection-in-the-portal/README.es.md), [Seguir una petición](../../../modules/m00/following-a-request/README.es.md)

## Pregunta 5

**Respuesta:** C. Pedir la contraseña otra vez, y enviar un aviso al correo anterior

Con el correo nuevo, quien visitó una sesión pide un código y se vuelve dueño de la cuenta. La contraseña pedida otra vez demuestra más que una sesión abierta, y el mensaje a la dirección anterior llega al dueño verdadero a tiempo para reaccionar. Un código enviado a la dirección nueva solo demuestra que el buzón nuevo existe, y es del atacante. La página del perfil avisa a alguien que tal vez no la abra en meses, y un dominio válido no dice nada sobre el dueño.

**Lecciones:** [Recuperación segura de contraseña](../../../modules/m03/safe-password-reset/README.es.md), [Terminar una sesión](../../../modules/m03/ending-a-session/README.es.md)

## Pregunta 6

**Respuesta:** `plan A, salaries`

En SQL, `AND` une antes que `OR`. La base de datos lee "notas del equipo rojo con este texto" o "cualquier nota archivada", así que los salarios del equipo azul también salen. Los parámetros están bien, y no hay inyección: la regla del equipo está ahí y no cubre toda la condición. Unos paréntesis alrededor del `OR` reparan esta consulta. Escribir la regla del equipo en un solo lugar, fuera del texto que edita cada persona, repara la siguiente.

**Lecciones:** [Separar las empresas](../../../modules/m04/separating-companies/README.es.md)

## Pregunta 7

**Respuesta:** `3`

El origen es el esquema, el host y el puerto. La primera dirección cambia solo la ruta. La segunda escribe el puerto que `https` ya usa, así que nada cambia. La tercera escribe el host en mayúsculas, y los nombres de host no hacen esa diferencia. La cuarta tiene otro esquema y, con él, otro puerto. La quinta es otro host, aunque es del mismo sitio. Una comparación de textos encontraría solo la primera, así que compara las tres partes después de leer la dirección.

**Lecciones:** [En qué confía el navegador](../../../modules/m05/what-the-browser-trusts/README.es.md)

## Pregunta 8

**Respuesta:** B. La clave nueva firma desde hoy, y la anterior solo comprueba enlaces 7 días más

Aquí el servicio firma y comprueba, así que las dos tareas pueden cambiar en días diferentes. Desde el primer día, ningún enlace nuevo depende de la clave anterior, y después de 7 días el último enlace que la necesita ya venció. Si la clave anterior sigue firmando, siempre hay un enlace que la necesita, así que los planes que siguen firmando con ella llevan la misma ruptura a un día posterior. Pedir a todos un enlace nuevo es correcto cuando la clave se filtró, y aquí nadie la tiene.

**Lecciones:** [Cambiar una clave en uso](../../../modules/m06/changing-a-key-in-use/README.es.md)

## Pregunta 9

**Respuesta:** Falso

Nadie deshace el hash, y nadie lo necesita. Diez de los dieciséis dígitos están en la tabla, así que faltan solo seis: un millón de posibilidades. Un programa calcula el SHA-256 de cada una y compara, en segundos, en una computadora común. Un hash solo esconde un valor cuando hay demasiados valores para probar. La mejor respuesta es no guardar el número: una empresa de pagos lo guarda y le da a la tienda una referencia aleatoria.

**Lecciones:** [Hash, firma o cifrado](../../../modules/m06/choosing-the-right-tool/README.es.md), [Guardar menos datos personales](../../../modules/m06/keeping-less-personal-data/README.es.md)

## Pregunta 10

**Respuesta:** `127.0.0.1`

En una dirección, lo que viene antes de `@` es el nombre de una persona, y el host viene después. Entonces el texto empieza como la dirección buena, y la petición va a la propia máquina del servicio. La comprobación miró las letras, y el cliente mira las partes. Lee primero la dirección, compara el esquema, el host y el puerto con una lista corta y rechaza una dirección que tenga nombre de persona.

**Lecciones:** [Direcciones que vienen de visitantes](../../../modules/m07/addresses-from-visitors/README.es.md), [Un cliente externo seguro](../../../modules/m07/a-safe-outgoing-client/README.es.md)

## Pregunta 11

**Respuesta:** D. Correr como máximo dos informes a la vez, fuera de la petición, y uno por persona

Diez pulsaciones están muy por debajo del límite de 60, y ocupan los diez procesos por un minuto y medio. Lo que importa aquí es cuánto trabajo corre al mismo tiempo, y no cuántas peticiones llegan. Con pocos lugares para ese trabajo, el resto del sitio conserva sus procesos, y la segunda pulsación puede recibir "ya se está creando". Más procesos llevan el número de diez a veinte. Un límite menor de peticiones perjudica a quien solo lee páginas, y una espera mayor en el navegador deja los procesos tan ocupados como antes.

**Lecciones:** [Límites para el trabajo costoso](../../../modules/m07/limits-on-expensive-work/README.es.md)

## Pregunta 12

**Respuesta:** A. Apagar las miniaturas hoy, y preparar la actualización con fecha y responsable

El fallo tiene alcance, porque la biblioteca lee lo que envía un visitante, y el resultado es el peor posible. Entonces el camino hasta ella debe cerrarse hoy, aunque una función descanse dos semanas, y la actualización queda con fecha. Esperar con la puerta abierta es confiar en la suerte. Una cuenta es fácil de crear, así que no es una protección. Instalar una versión mayor sin leer ni probar puede romper las subidas, y entonces alguien vuelve a la anterior con prisa.

**Lecciones:** [Paquetes de los que dependes](../../../modules/m08/packages-you-depend-on/README.es.md)

---

[Guía](../../../docs/localized/README.es.md) · [Volver a los enunciados](../../../quizzes/mid/README.es.md)

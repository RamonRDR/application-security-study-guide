# Quiz Junior: respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Pregunta 1

**Respuesta:** C. La página del enlace muestra el resultado sin preguntar quién la abrió

Solo esta frase nombra algo del sistema que puede cambiar: la página puede empezar a preguntar quién está ahí. El vecino curioso es una amenaza y existe aunque la página sea perfecta. Las otras dos hablan del tamaño del daño y de la probabilidad. Ayudan a decidir qué corregir primero, y ninguna dice qué corregir.

**Lecciones:** [Qué es la seguridad de aplicaciones](../../../modules/m00/what-is-application-security/README.es.md)

## Pregunta 2

**Respuesta:** A. Nada sobre la regla, porque ninguna función responde en la dirección que pide

La función responde en `/reports/7`, y la prueba pide `/report/7`. Ninguna función tiene esa dirección, así que la respuesta es 404 y la prueba queda en verde por el motivo equivocado. Con la dirección correcta, la persona desconocida recibe 200 y el informe completo. Una prueba que espera una respuesta exacta, como 401, habría fallado y mostrado el error. FastAPI no agrega un login por su cuenta, y el informe 7 existe: esa función responde para cualquier número.

**Lecciones:** [Tu primera prueba de seguridad](../../../modules/m00/your-first-security-test/README.es.md)

## Pregunta 3

**Respuesta:** D. Un socio que cancela la reserva de otra persona recibe 404, y la reserva sigue ahí

Dice quién actúa, qué hace, qué recibe y qué debe seguir siendo cierto después, así que una prueba puede enviar la petición y mirar los dos efectos. La frase con `check_owner` describe una solución: la función puede llamarse e ignorarse, o desaparecer el año que viene, y la regla seguiría siendo necesaria. Las otras dos son deseos. Dos personas las leerían e imaginarían dos sistemas distintos.

**Lecciones:** [Requisitos de seguridad](../../../modules/m01/security-requirements/README.es.md)

## Pregunta 4

**Respuesta:** `4 0`

En la primera consulta, la comilla del visitante cierra el texto, y `OR 'a' = 'a'` pasa a ser parte del comando. Esa condición es verdadera para todas las filas, así que la cuenta tiene los cuatro eventos, también los dos que no son públicos. En la segunda, todo el texto viaja como un valor. Ninguna ciudad tiene ese nombre, y la cuenta es cero. No se quitó nada del texto: la única diferencia es que la base de datos sabe dónde empieza y termina el valor.

**Lecciones:** [Inyección de SQL en el portal](../../../modules/m02/sql-injection-in-the-portal/README.es.md), [Datos que se convierten en código](../../../modules/m02/data-that-becomes-code/README.es.md)

## Pregunta 5

**Respuesta:** B. El programa activa la opción, porque es él quien decide qué significa cada argumento

La lista aleja el shell, pero no le dice a `resize` qué argumento es un nombre. Por convención, lo que empieza con guion es una opción, y `argparse` la sigue: la lista de fotos queda vacía y la opción se activa. Un `--` antes del nombre, o rechazar los nombres que empiezan con guion, cierra esa segunda puerta. Las comillas no cambian nada aquí, porque ningún shell las lee, y Python pasa el texto como es.

**Lecciones:** [Ejecutar comandos del sistema](../../../modules/m02/running-system-commands/README.es.md)

## Pregunta 6

**Respuesta:** `admin`

Base64 solo escribe bytes con letras comunes. Mia lo lee de vuelta sin ninguna clave, cambia una palabra y lo escribe otra vez de la misma forma, y el servidor no tiene nada con qué comparar. Un HMAC mostraría el cambio, aunque el rol seguiría siendo legible. La reparación más simple es guardar el rol en la base de datos y darle al navegador solo un identificador aleatorio de sesión.

**Lecciones:** [Hash, firma o cifrado](../../../modules/m06/choosing-the-right-tool/README.es.md), [Seguir una petición](../../../modules/m00/following-a-request/README.es.md)

## Pregunta 7

**Respuesta:** D. La tienda y el blog, porque `Domain` también cubre los subdominios

`Domain` abre la cookie al host y a todos sus subdominios. Quien controla el blog antiguo encuentra las sesiones de la tienda en las peticiones que recibe. Sin `Domain`, solo la recibe el host que creó la cookie. `HttpOnly` la esconde de los scripts y no dice nada sobre qué servidores la reciben. `Secure` pide HTTPS, que el blog también tiene.

**Lecciones:** [Proteger la cookie de sesión](../../../modules/m03/protecting-the-session-cookie/README.es.md)

## Pregunta 8

**Respuesta:** A. Un lector envía el número de un préstamo de otro lector

La función pregunta por el rol y si el préstamo existe, y nunca compara la persona del préstamo con la persona de la sesión. Un lector con el préstamo de otra persona pasa las dos preguntas. El visitante se detiene en la sesión. El bibliotecario recibe 403, porque el rol es otro, y el número que no existe recibe 404. Esas tres peticiones terminan en un rechazo y te harían creer que la función está protegida.

**Lecciones:** [El pedido de otra persona](../../../modules/m04/the-order-of-someone-else/README.es.md)

## Pregunta 9

**Respuesta:** Falso

La dirección ya salió del servidor y llegó a un teléfono que el pasajero controla. Cualquier programa puede enviar la misma petición y leer la respuesta completa. La pantalla decide qué es cómodo ver, y el servidor decide qué se entrega. La reparación es una lista de los campos que esa respuesta puede tener, para que una columna nueva de la tabla no salga sola.

**Lecciones:** [Campos que nadie debería enviar](../../../modules/m04/fields-nobody-should-send/README.es.md)

## Pregunta 10

**Respuesta:** `<h1>Fish &amp;amp; chips</h1>`

El primer escape cambia `&` por `&amp;`, y el segundo cambia otra vez el `&` de ese resultado. El navegador deshace solo uno de los dos, así que el cliente lee `Fish &amp; chips` en el menú. No se ejecuta nada peligroso, y el nombre honesto queda dañado. Guarda lo que la persona escribió y escapa una vez, donde el texto entra en la página. Un colega que quita el escape de la página para arreglar el menú abre la puerta a los scripts.

**Lecciones:** [Scripts en un comentario](../../../modules/m05/scripts-in-a-comment/README.es.md)

## Pregunta 11

**Respuesta:** B. `../../config.yaml`

`replace` lee el texto una vez. Quita `../` del medio de `....//`, y lo que queda a los dos lados se junta y forma otro `../`. La propia limpieza construyó la salida de la carpeta. Repetir el reemplazo resuelve este texto y no una ruta completa, que no tiene puntos. Pregunta dónde termina la ruta final, o busca el nombre en una tabla y nunca lo uses como ruta.

**Lecciones:** [Rutas que escapan](../../../modules/m07/paths-that-escape/README.es.md)

## Pregunta 12

**Respuesta:** C. Que nadie registró un fallo de esta versión en la lista que lee la herramienta

La herramienta compara un nombre y una versión con una lista pública. Un paquete de la semana pasada probablemente no está en ella, sea bueno, descuidado o dañino desde el primer día. La herramienta no lee el código y no comprueba quién es el autor. El hash responde otra pregunta: si el archivo es el mismo que elegiste. Antes de agregar el paquete, pregunta si lo necesitas, quién lo mantiene y qué hace al instalarse.

**Lecciones:** [Paquetes de los que dependes](../../../modules/m08/packages-you-depend-on/README.es.md)

---

[Guía](../../../docs/localized/README.es.md) · [Volver a los enunciados](../../../quizzes/junior/README.es.md)

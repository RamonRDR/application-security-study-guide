# Simulacro de entrevista Junior: respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Etapa 1: Un fallo que encontraste y corregiste

Fue en un proyecto de estudio mío, una aplicación donde las personas que comparten una casa dividen las cuentas. Un día escribí un gasto llamado "Fiesta de Juana d'Arc", lo busqué, y la página se rompió. Me dio curiosidad: ¿por qué un apóstrofo rompe una búsqueda? Con otro texto, la página mostró los gastos de todas las casas, también las notas privadas. Para las personas, eso significa que alguien desconocido con una cuenta podía leer cuánto gasta otra familia en medicinas o en alquiler. Bastaban un login y una línea de texto, así que dejé las otras tareas y lo corregí.

Antes de cambiar el código, escribí dos pruebas. El texto extraño no debe encontrar nada, y "Fiesta de Juana d'Arc" debe encontrar un gasto. Las dos fallaron, y leí cada fallo para tener la certeza de que era por el motivo correcto. La causa era que el texto de la búsqueda se unía al SQL, así que la base de datos leía una parte como comando. Mi primera idea fue rechazar el apóstrofo, pero el gasto honesto tiene uno. Entonces envié el texto como parámetro, separado del comando, y las dos pruebas pasaron.

Después busqué la misma forma en el resto del código y encontré otra consulta, en el resumen del mes. La corregí de la misma manera. Era mi propia copia, en mi máquina. Lo que no comprobé son los lugares donde un texto entra en una página o en un archivo, y esa fue mi siguiente tarea.

**Rúbrica**

- Dice quién podía perder qué, en palabras sin tecnología
- Nombra la causa, y no solo el ataque
- Demostró el fallo antes de la reparación, con una prueba que falló por el motivo correcto
- Comprobó que el uso normal sigue funcionando, y dice qué no comprobó
- Deja claro que la prueba fue en un sistema donde estaba permitida

## Etapa 2: Lee esta función

Empiezo por lo que elige el visitante: `pet_id` y `file`. `pet_id` es un número entero, porque el framework lo comprueba. `file` es un texto cualquiera.

El peor problema para mí es `os.remove` con ese texto. Con `../../app/main.py`, o con otra ruta que sale de la carpeta, un cliente borra cualquier archivo que el proceso pueda borrar. El segundo es que nadie compara el dueño. La consulta encuentra la mascota y nunca mira a `person`, así que cualquier cliente borra fotos de las mascotas de otros. El tercero es la última consulta: `file` se une al SQL, así que una comilla cambia el comando, y aquí el comando borra filas. El cuarto es que un GET cambia datos. Un enlace en un correo o una imagen en otra página basta para que el navegador del dueño borre una foto. El último es la respuesta, que entrega toda la fila de la mascota, tal vez con notas de la clínica.

Lo repararía así: un POST con el token del formulario, y la mascota buscada por su número y por `person.client` juntos, con 404 cuando no está. Después busco la foto en la tabla con parámetros, y el nombre del archivo en el disco viene de esa fila, nunca de la petición. La respuesta dice solo que se borró.

La consulta con `pet_id` también usa una f-string. No es un ataque hoy, porque el valor es un número, pero también la escribiría con un parámetro. Escribiría las pruebas primero: otro cliente recibe 404 y la foto sigue ahí, y el dueño borra una.

**Rúbrica**

- Empieza por los valores que elige el visitante
- Encuentra que nadie compara el dueño de la mascota con la persona
- Encuentra la ruta y el SQL que `file` puede cambiar
- Ve que un GET no debería borrar, y lo explica con un enlace de otra página
- Ordena los problemas con un motivo, y no llama inyección abierta al número entero

## Etapa 3: "Alguien entró en mi cuenta"

Primero escucho y anoto: quién llama, qué cuenta, qué vieron, a qué hora y en qué zona horaria. Devuelvo la llamada al número que ya tenemos, porque quien llamó también puede ser el atacante. Después voy enseguida con la otra persona de desarrollo. En mi tercera semana no decido esto por mi cuenta, y alguien tiene que liderar y anotar las horas.

Antes de reparar algo, copiamos el log y las filas de la cuenta. Después, la acción más pequeña que lo detiene: terminar las sesiones de esta cuenta, cancelar los códigos de restablecimiento y hacer que la clínica elija una contraseña nueva por un camino seguro. Si alguien está cambiando citas ahora mismo, primero terminamos las sesiones y anotamos que lo hicimos. También miraría si se cambió el correo o el segundo factor de la cuenta, porque con ellos la persona vuelve.

En el log busco los logins de anoche: desde qué dirección, después de cuántos rechazos, y si la misma dirección aparece en otras clínicas. También puede ser alguien que dejó la clínica y todavía sabe la contraseña, o un colega de otro turno, así que pregunto sin acusar.

A la clínica le digo: "Gracias por llamar. Cerramos las sesiones abiertas y estamos viendo qué pasó. Por favor, comprueben las citas de hoy con el papel o la lista de teléfonos, porque todavía no sabemos cuáles son correctas. Vuelvo a llamar a las 11, también si no tengo novedades." No digo que no se vio nada más, porque no lo sé.

**Rúbrica**

- Llama enseguida a alguien con más experiencia, y sabe quién lidera
- Confirma quién llama por un contacto que ya existía
- Guarda una copia del log antes de los cambios, o explica por qué la contención fue primero
- Termina las sesiones, y no solo cambia la contraseña
- Le promete a la clínica una hora para la próxima noticia, y nada que no se sepa

## Etapa 4: "La página ya lo comprueba"

Diría que la comprobación en la página es buena y la mantendría: la persona ve el error mientras escribe. Pero la página corre en la computadora del visitante. Cualquier programa puede enviar la petición sin ella, y también una versión vieja de la página o nuestra propia aplicación de teléfono. El servidor es el único lugar que ve todas las peticiones.

Lo mostraría en vez de discutirlo. Corro el sistema en mi máquina y envío un peso de 0 y uno de 5000 con el cliente de pruebas. Si los dos se guardan, nadie tiene que creerme.

Antes de escribir la regla, tengo una pregunta para la clínica: ¿de 1 a 100 es correcto? Un pájaro pesa menos de 100 gramos, y un caballo, 500 kilos. Un límite equivocado hace que las personas escriban un peso falso para poder seguir, y aquí eso es peligroso. Tal vez el límite depende de la especie.

Mis pruebas: un peso normal se guarda y aparece en la página. Los dos límites se aceptan. Un poco por debajo, un poco por encima, un número negativo, un campo vacío y un texto reciben 422, y el peso anterior sigue en la tabla. También quiero la regla en un solo lugar, con un nombre, porque el formulario de una mascota nueva y el de una visita la usan. Esto no demuestra que el peso sea verdadero. Para la dosis, quien atiende todavía debe confirmarlo.

**Rúbrica**

- Explica que la página corre del lado del visitante, y aun así mantiene su comprobación
- Propone mostrarlo con una petición, con respeto por el colega
- Tiene pruebas para valores buenos, para los límites y para valores malos
- Comprueba que un valor rechazado no cambia los datos
- Pregunta al negocio si los límites son correctos

**Lecciones:** [Demostrar, corregir y comprobar](../../../../modules/m00/prove-fix-and-check/README.es.md), [Tu primera prueba de seguridad](../../../../modules/m00/your-first-security-test/README.es.md), [Inyección de SQL en el portal](../../../../modules/m02/sql-injection-in-the-portal/README.es.md), [Validar en la frontera](../../../../modules/m02/validating-at-the-border/README.es.md), [Terminar una sesión](../../../../modules/m03/ending-a-session/README.es.md), [El pedido de otra persona](../../../../modules/m04/the-order-of-someone-else/README.es.md), [Formularios de otro sitio](../../../../modules/m05/forms-from-another-site/README.es.md), [Rutas que escapan](../../../../modules/m07/paths-that-escape/README.es.md), [Eventos que merecen una alerta](../../../../modules/m08/events-worth-an-alert/README.es.md)

---

[Guía](../../../../docs/localized/README.es.md) · [Volver a los enunciados](../../../../interviews/mocks/junior/README.es.md)

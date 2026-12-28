# Preguntas de entrevista técnica: respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Pregunta 1

**¿Cuál es la diferencia entre validar un texto y escaparlo? ¿Cuándo necesitas cada uno?**

Validar pregunta si acepto el valor. Escapar pregunta cómo lo escribo en cierto lugar. Ocurren en dos momentos diferentes: valido cuando el dato entra, y escapo cuando sale hacia otro lenguaje, como HTML.

Piensa en un sitio de recetas. El número de porciones debe ser de 1 a 50, así que rechazo cualquier otra cosa en la entrada. El título es texto libre. `Fish & chips <30 min` es un buen título, y si rechazo los signos, solo molesto a un cocinero honesto. Pero si lo pongo en la página como está, el navegador puede leer una parte como una etiqueta. Entonces lo acepto, lo guardo como se escribió, y lo escapo en la página.

No escapo al guardar, porque el mismo título también va a un correo y a una aplicación, y cada uno tiene otras reglas. Si solo pudiera conservar uno contra scripts en una página, sería el escape.

**Rúbrica**

- Dice que la validación decide qué entra y el escape decide cómo se escribe.
- Ubica cada uno en su momento: entrada y salida.
- Da un texto válido que aún es peligroso en un lugar.
- Explica por qué escapar al guardar es un error.

**Lecciones:** [Validar en la frontera](../../../modules/m02/validating-at-the-border/README.es.md), [Scripts en un comentario](../../../modules/m05/scripts-in-a-comment/README.es.md)

## Pregunta 2

**Un colega quita las comillas de todo texto antes de usarlo en SQL. ¿Por qué prefieres parámetros?**

Porque limpiar intenta adivinar todo texto peligroso, y un parámetro no necesita adivinar. Con un parámetro, la consulta va a la base de datos con una marca en el lugar del valor, y el valor va al lado. La base de datos ya sabe qué es comando, así que ningún valor puede cambiarlo.

La limpieza falla por los dos lados. Imagina una clínica que busca por edad, con `WHERE age > ` y el texto unido después. No hay comillas en esa consulta, así que quitarlas no impide nada: alguien envía `0 OR 1=1` y recibe todas las filas. Y el lado honesto también pierde, porque el paciente Sean O'Hara se vuelve otra persona.

También diría dónde terminan los parámetros: reemplazan un valor, y nunca el nombre de una columna o la dirección de un orden. Para esos, elijo de una lista fija en el código. Validar la edad como número sigue siendo bueno, pero como una regla del dato, y no como la defensa.

**Rúbrica**

- Explica que un parámetro envía el valor separado del comando.
- Muestra un ataque que pasa la limpieza.
- Muestra un valor honesto que la limpieza arruina.
- Dice qué no puede reemplazar un parámetro y qué hacer ahí.

**Lecciones:** [Inyección de SQL en el portal](../../../modules/m02/sql-injection-in-the-portal/README.es.md), [Datos que se convierten en código](../../../modules/m02/data-that-becomes-code/README.es.md)

## Pregunta 3

**Explica hash, cifrado y firma a alguien que mezcla los tres. Da un uso de cada uno.**

Empiezo por la pregunta que responde cada uno. El cifrado responde "¿quién puede leer esto?". Quien tiene la clave recupera el texto. La firma responde "¿quién escribió esto, y cambió?". No oculta nada. El hash responde "¿es el mismo contenido?". No tiene clave ni vuelta atrás.

En una aplicación de farmacia, cifraría la copia de seguridad que va a otra empresa, porque un día necesitamos leerla otra vez. Firmaría la receta que envía la médica, para que la farmacia compruebe quién la escribió y que nadie cambió la dosis. Y publicaría el hash del instalador, para que una persona vea si la descarga llegó entera.

Las contraseñas son el caso especial. La aplicación nunca necesita leer una, así que cifrar es incorrecto: una clave robada las abre todas. Un hash común también es incorrecto, porque es rápido y un atacante puede probar millones. Uso una función lenta hecha para contraseñas, con una sal diferente para cada persona.

**Rúbrica**

- Da la pregunta o el propósito de cada herramienta, no solo el nombre.
- Dice cuáles necesitan una clave y cuál se puede deshacer.
- Elige un uso adecuado para cada uno.
- Explica por qué las contraseñas necesitan un hash lento con sal.

**Lecciones:** [Hash, firma o cifrado](../../../modules/m06/choosing-the-right-tool/README.es.md), [Actualizar contraseñas guardadas](../../../modules/m06/upgrading-stored-passwords/README.es.md)

## Pregunta 4

**¿Cuándo respondes 403, y cuándo respondes 404, a alguien que no puede ver algo?**

Pregunto qué cuenta el propio rechazo. Un 403 dice "esto existe, y no es para ti". Si la existencia no es un secreto, eso es honesto y ayuda a la persona. Si la existencia ya es información, respondo 404, exactamente como para algo que no existe.

En un sistema de hospital, todos saben que hay una página de la farmacia. Una persona de enfermería que la abre sin permiso recibe 403, y sabe a quién pedírselo. Pero una petición del historial de un paciente de otra unidad recibe 404. Con un 403, alguien podría probar los nombres de sus vecinos y descubrir quién fue tratado ahí.

El 404 debe ser igual en todo: el mismo texto, las mismas cabeceras, y ningún error que solo aparezca para un registro real. En el log, escribo el motivo verdadero, para que el equipo distinga un rechazo de una dirección equivocada. Y antes de los dos viene el 401: ese es para cuando no sé quién está pidiendo.

**Rúbrica**

- Decide por lo que revela la existencia de la cosa.
- Da un ejemplo de cada respuesta.
- Dice que el 404 debe ser igual al de algo que no existe.
- Separa los dos del 401.

**Lecciones:** [Funciones que solo oculta el menú](../../../modules/m04/functions-hidden-by-the-menu/README.es.md), [El pedido de otra persona](../../../modules/m04/the-order-of-someone-else/README.es.md)

## Pregunta 5

**Cada ruta de una API comprueba el rol de la persona. ¿Eso basta? Explica con un ejemplo.**

Es necesario, y es solo la mitad. El rol dice qué tipo de cosa puede hacer una persona. La propiedad dice sobre qué registro. Una comprobación del rol no puede responder la segunda pregunta, porque todos los que tienen el mismo rol reciben el mismo sí.

En una escuela, el rol "profesor" puede escribir notas. Si la ruta solo comprueba eso, quien enseña música puede cambiar una nota de la clase de matemáticas, enviando otro número de clase. Lo que faltó fue la comparación entre este profesor y esta clase.

Las pongo en dos lugares. El rol se comprueba en la entrada de la ruta, donde una tabla muestra todas las reglas. La propiedad va en la consulta, como "esta clase, donde trabaja este profesor", así que el registro de otra persona ni siquiera se encuentra. Para probarlo, uso dos personas con el mismo rol. Con un profesor y un alumno, las pruebas quedan verdes y el fallo sigue. Y la identidad siempre viene de la sesión, nunca de un campo de la petición.

**Rúbrica**

- Dice que el rol responde "qué" y la propiedad responde "sobre qué registro".
- Da un ejemplo con dos personas del mismo rol.
- Pone la propiedad cerca de la consulta, y toma la identidad de la sesión.
- Dice cómo probarlo.

**Lecciones:** [El pedido de otra persona](../../../modules/m04/the-order-of-someone-else/README.es.md), [Separar las empresas](../../../modules/m04/separating-companies/README.es.md)

## Pregunta 6

**La cookie de sesión tiene `SameSite=Lax`. ¿Los formularios todavía necesitan un token contra CSRF?**

En la mayoría de las aplicaciones mantengo los dos, porque responden en lugares diferentes. `SameSite=Lax` es una instrucción para el navegador: no envíes esta cookie con un formulario que viene de otro sitio. El token es una prueba que comprueba mi servidor: este formulario vino de una de mis páginas.

Lax deja algunas puertas. Un sitio es más ancho que un origen. Si la empresa tiene un foro en `forum.shop.example` y alguien pone un script ahí, un formulario suyo hacia `account.shop.example` es del mismo sitio, y la cookie va. Lax también deja ir la cookie cuando una persona sigue un enlace, así que un GET que cambia algo queda abierto. Y depende del navegador.

El token cubre el foro, porque esa página no puede leer la mía. No cubre un script dentro de mi propia página, que puede leer el token: ese es otro fallo. ¿Cuándo lo dejaría fuera? En una API que recibe un token en una cabecera, y ninguna cookie, el navegador no añade nada por sí solo, así que no hay CSRF que impedir.

**Rúbrica**

- Dice que uno lo aplica el navegador y el otro el servidor.
- Da un caso que `SameSite=Lax` deja pasar.
- Dice que el token no impide un script en la propia página.
- Nombra un caso en que CSRF no se aplica.

**Lecciones:** [Formularios de otro sitio](../../../modules/m05/forms-from-another-site/README.es.md), [Proteger la cookie de sesión](../../../modules/m03/protecting-the-session-cookie/README.es.md)

## Pregunta 7

**Ocurre un error inesperado en tu servicio. ¿Qué recibe el visitante, y qué guardas?**

Necesitan cosas diferentes, así que reciben textos diferentes. El visitante necesita saber que falló, si tiene sentido probar otra vez, y cómo pedir ayuda. El equipo necesita la causa.

Supón que una empresa de autobuses vende boletos, y el pago se rompe. El visitante recibe el estado 500, una frase corta y una referencia aleatoria, como "no pudimos terminar, no se cobró tu tarjeta, referencia 7Q2F". La frase sobre la tarjeta debe ser verdad, así que solo la escribo si el código lo sabe. En el log, con la misma referencia, guardo la excepción, el lugar en el código, la ruta y el número del pedido.

Nunca envío el texto de la excepción, porque puede mostrar una consulta, una ruta del servidor o un valor de otra persona. Tampoco respondo 200 con una disculpa, porque otros programas lo creerían. Y en el log también tengo cuidado: el número de la tarjeta no va ahí.

**Rúbrica**

- Separa lo que necesita el visitante de lo que necesita el equipo.
- Une los dos con una referencia que no se adivina.
- Dice qué puede revelar un texto de error.
- Usa el estado correcto, y deja los secretos fuera del log también.

**Lecciones:** [Errores que hablan de más](../../../modules/m02/errors-that-say-too-much/README.es.md), [Eventos que merecen una alerta](../../../modules/m08/events-worth-an-alert/README.es.md)

## Pregunta 8

**"Todo el sitio usa HTTPS, así que los datos están seguros." ¿Qué es verdad en esta frase, y qué falta?**

Lo que es verdad es sobre el camino. HTTPS oculta el contenido entre el navegador y el servidor, nota si alguien lo cambia en el camino, y muestra que el servidor realmente responde por ese nombre. En la red de un hotel, eso importa mucho.

Lo que falta es sobre los dos extremos. HTTPS no sabe quién es la persona ni qué puede ver. Piensa en el sitio de un condominio, donde cada vecino ve las cuentas. Si cambio el número del apartamento en la dirección y veo la cuenta de otro, esa petición estaba perfectamente cifrada. Lo mismo pasa con una contraseña fácil de adivinar, un script en un comentario, y una copia de seguridad que alguien dejó abierta.

También está el lado de adentro. Muchas veces HTTPS termina en un proxy, y desde ahí la petición sigue sin él, así que pregunto dónde termina. Entonces mi frase sería: "nadie en el camino lee o cambia los datos", y después preguntaría por el resto.

**Rúbrica**

- Dice qué da HTTPS: secreto, integridad y la identidad del servidor.
- Da un fallo que pasa dentro de una petición cifrada.
- Pregunta dónde termina el cifrado.
- Corrige la frase sin llamar inútil a HTTPS.

**Lecciones:** [Comprobar el otro lado](../../../modules/m06/checking-the-other-side/README.es.md), [Fronteras de confianza](../../../modules/m01/trust-boundaries/README.es.md)

## Pregunta 9

**Un producto nuevo necesita un login. ¿Cómo eliges entre una sesión en el servidor y un JWT?**

Empiezo con una pregunta: ¿qué tan rápido debemos poder terminar un login? Con una sesión, el navegador tiene un número aleatorio y los datos se quedan conmigo. Borro la fila, y termina ahora. Con un JWT, los datos viajan en el token, y cualquier servicio con la clave puede comprobarlos solo. Eso es útil, y también significa que nadie me pregunta otra vez hasta que venza.

Para un sitio de cursos, con páginas y una base de datos, elijo la sesión. La consulta cuesta poco, y "salir de todos los dispositivos" es un comando.

Para una aplicación donde seis servicios reciben a la persona, puedo usar un JWT de cinco o diez minutos entre ellos, con el algoritmo, el emisor, la audiencia y la fecha comprobados. Algo con estado queda detrás, para renovar o rechazar. Si el equipo quiere una lista de tokens cancelados consultada en cada petición, digo que construimos una sesión otra vez, con más piezas.

**Rúbrica**

- Compara dónde viven los datos y quién puede comprobarlos.
- Usa el fin de un login como criterio.
- Decide para un caso concreto, y dice qué cambiaría la decisión.
- Nombra las comprobaciones o los costos de un JWT.

**Lecciones:** [Errores comunes con JWT](../../../modules/m03/mistakes-with-jwt/README.es.md), [Terminar una sesión](../../../modules/m03/ending-a-session/README.es.md)

## Pregunta 10

**Un chat muestra una vista previa de cualquier enlace que envía una persona, y el servidor abre el enlace. ¿Qué te preocupa, y qué haces?**

La persona elige la dirección y mi servidor hace la visita, desde dentro de nuestra red. Esto es SSRF. Un enlace a un panel interno, o a la dirección donde una nube guarda las credenciales de la máquina, aparecería como una linda vista previa.

Una lista de direcciones malas no lo resuelve. El mismo lugar tiene muchas formas de escribirse, un nombre inofensivo puede apuntar a un número interno, una página buena puede redirigir, y la respuesta del DNS puede cambiar entre mi comprobación y mi llamada. Cuando los destinos son conocidos, uso una lista corta de los permitidos. Un chat no puede hacerlo, porque cualquier sitio público es válido.

Entonces aquí pongo a ese visitante en un lugar separado. Un servicio pequeño, en una red que no alcanza nada interno, sin credenciales. En él, resuelvo el nombre, acepto solo números públicos, llamo al número que comprobé, y repito esto en cada redirección. También limito tiempo, tamaño y tipo, y devuelvo solo el título y una imagen.

**Rúbrica**

- Explica que el servidor va adonde la persona no puede.
- Da dos razones por las que falla una lista de direcciones malas.
- Elige una lista de direcciones permitidas cuando es posible, y dice por qué aquí no lo es.
- Aísla la red, y limita redirecciones, tiempo y tamaño.

**Lecciones:** [Direcciones que vienen de visitantes](../../../modules/m07/addresses-from-visitors/README.es.md), [Un cliente externo seguro](../../../modules/m07/a-safe-outgoing-client/README.es.md)

## Pregunta 11

**¿Qué resuelve una Content Security Policy, y qué deja abierto?**

Es una segunda defensa contra scripts que entran en una página. La primera es escribir cada texto en la forma correcta para su lugar. La política es para el día en que alguien se olvida. Le dice al navegador qué scripts pueden correr, así que un script insertado aparece en la página y no hace nada.

Solo funciona bien si es estricta. En un sitio de noticias, usaría un nonce, nuevo en cada respuesta, en nuestros propios scripts. Si la política tiene `'unsafe-inline'` sin un nonce o un hash, el script insertado también corre, y la cabecera es casi solo decoración.

Deja muchas cosas abiertas. Un texto insertado sin script todavía puede mentirle al lector, por ejemplo con un aviso falso y un enlace. Y no hace nada en el servidor: ni por la inyección en SQL, ni por el permiso. El costo está en las páginas viejas y en los scripts de socios, así que empiezo en el modo que solo informa, leo qué se rompería, y después la activo.

**Rúbrica**

- La presenta como una segunda defensa, después del escape.
- Dice qué hace débil a una política.
- Da dos cosas que no resuelve.
- Tiene un plan para activarla sin romper las páginas.

**Lecciones:** [Política de contenido (CSP)](../../../modules/m05/content-security-policy/README.es.md), [Scripts en un comentario](../../../modules/m05/scripts-in-a-comment/README.es.md)

## Pregunta 12

**¿Cómo limitas los intentos de contraseña sin dejar que un atacante bloquee a las personas fuera de sus cuentas?**

El límite debe costarle más al atacante que al dueño. Un bloqueo después de cinco contraseñas equivocadas hace lo contrario: cualquiera que sepa mi nombre puede cerrar mi cuenta cada mañana.

Para un sitio que vende entradas de conciertos, combino algunos contadores. Por nombre y dirección juntos, un límite pequeño detiene a una máquina contra una persona, y el dueño todavía entra desde su casa. Solo por dirección, un límite mucho más alto, porque una universidad puede compartir una. Solo por nombre, no cierro la puerta. Hago más lentos los próximos intentos, o pido una prueba más, y aviso al dueño. Un dispositivo que ya entró correctamente tiene su propio contador, así que el dueño casi nunca nota un ataque.

Ningún límite detiene a alguien con mil direcciones y un intento por cada nombre. Para eso, miro el total de rechazos, rechazo las contraseñas filtradas, y ofrezco un segundo factor. Los números dependen del público, así que empezaría midiendo cuántas veces fallan las personas honestas.

**Rúbrica**

- Explica cómo un bloqueo por nombre ayuda al atacante.
- Combina contadores, y dice qué detiene cada uno.
- Nombra un ataque que los límites no ven, y otra medida.
- Dice que los números dependen del caso y necesitan una medición.

**Lecciones:** [Limitar los intentos de contraseña](../../../modules/m03/limiting-password-guesses/README.es.md), [Límites para el trabajo costoso](../../../modules/m07/limits-on-expensive-work/README.es.md)

## Pregunta 13

**¿Qué datos escribes en un log de seguridad, y cuáles dejas fuera?**

Pienso en la persona que va a leerlo, de noche, con una pregunta: ¿qué pasó con esta cuenta? Entonces cada evento tiene la hora con su zona, la acción, quién la hizo, el origen, el objeto, y si fue aceptada o rechazada. En un banco de sangre, eso significa "la cuenta 82 abrió la ficha del donante 510, rechazado, desde esta dirección". Escribo los cambios de permiso, las exportaciones y los logins, no cada página que se abre.

Dejo fuera todo lo que abre una puerta: contraseñas, incluso equivocadas, tokens de sesión, códigos, y direcciones completas con un token dentro. También dejo fuera lo que el lector no necesita.

La filtración habitual es una línea que copia la petición entera "por un tiempo". Entonces elijo los campos, en vez de ocultar los malos.

Un log también es un depósito de datos personales. Necesita pocos lectores, una fecha para borrarse, y una copia que el servicio atacado no pueda cambiar. Cuánto tiempo depende de la ley y de qué tan tarde solemos notarlo.

**Rúbrica**

- Enumera los datos que responden quién, qué, cuándo, desde dónde y el resultado.
- Deja fuera los secretos, incluidas contraseñas equivocadas y tokens en direcciones.
- Elige campos en vez de copiar la petición.
- Habla de lectores, protección y un fin para el log.

**Lecciones:** [Eventos que merecen una alerta](../../../modules/m08/events-worth-an-alert/README.es.md), [Guardar menos datos personales](../../../modules/m06/keeping-less-personal-data/README.es.md)

## Pregunta 14

**El escáner de código de tu proyecto muestra cero hallazgos. ¿Qué concluyes, y qué haces después?**

Concluyo que ninguna de las formas que esta herramienta conoce aparece en los archivos que leyó. Es una buena noticia, y pequeña. Primero compruebo que realmente corrió: qué carpetas, qué lenguajes, qué reglas, y cuántas líneas alguien silenció.

Después pienso en lo que no puede saber. En un sistema de vacaciones, una persona no puede aprobar su propia solicitud. Esa es una regla de la empresa, y el código sin ella parece perfectamente normal. El escáner tampoco ve un permiso que falta, un paso fuera de orden, una configuración equivocada en producción, o un fallo en la forma en que dos servicios confían uno en el otro.

Entonces gasto ahí el tiempo de las personas. Enumero las rutas y pregunto de cada una quién puede usarla, y sobre qué registros. Escribo pruebas con dos personas del mismo rol. Leo las partes que tratan con login, dinero y archivos. El escáner se queda en el pipeline, porque nunca se cansa de los errores simples.

**Rúbrica**

- Limita la conclusión a las reglas y los archivos de la herramienta.
- Comprueba que la herramienta realmente corrió y qué se silenció.
- Da un ejemplo de una regla del negocio que no puede ver.
- Dice dónde usar el tiempo de las personas, y conserva la herramienta.

**Lecciones:** [Herramientas que leen código](../../../modules/m08/tools-that-read-code/README.es.md), [Revisar el control de acceso](../../../modules/m04/reviewing-access-control/README.es.md)

## Pregunta 15

**El front-end muestra un error de CORS, y un colega quiere aceptar todos los orígenes para seguir trabajando. ¿Qué dices?**

Primero pregunto qué tiene el servicio y cómo conoce a la persona. CORS no cierra un servidor. Abre a otras páginas lo que el navegador mantiene cerrado por defecto, así que la pregunta es qué páginas pueden leer estas respuestas.

Si es una tabla pública de feriados, sin login, `*` está bien y digo que sí. Si es el servicio de salarios con una cookie, aceptar cualquier origen y también credenciales significa que cualquier página que visite un empleado puede leer los salarios con su sesión. El navegador rechaza `*` junto con credenciales, y entonces la gente escribe código que copia el `Origin` de la petición a la respuesta. Es el mismo agujero, sin la advertencia.

Lo que propongo toma cinco minutos: una lista con los orígenes exactos, uno para producción y, solo en la configuración de desarrollo, la dirección local del front-end. Y diría que esto no protege contra formularios de otros sitios, ni contra programas que no son navegadores.

**Rúbrica**

- Dice que CORS abre la lectura, y no protege al servidor.
- Decide por los datos y por el uso de cookies.
- Reconoce el peligro de copiar `Origin` a la respuesta.
- Ofrece una solución rápida y exacta para el colega.

**Lecciones:** [CORS sin agujeros](../../../modules/m05/cors-without-holes/README.es.md), [En qué confía el navegador](../../../modules/m05/what-the-browser-trusts/README.es.md)

## Pregunta 16

**¿Cómo te aseguras de que nadie olvide la comprobación de permiso en la próxima ruta de una API con cien rutas?**

No cuento con la memoria. Cambio lo que pasa cuando alguien se olvida: una ruta sin regla debe rechazar, en vez de abrir.

En un servicio de alquileres, pondría una comprobación antes de cada ruta, que lee la regla declarada para ella. Sin regla, la respuesta es un rechazo y un mensaje claro en el log.

Después una prueba lee la lista de rutas de la aplicación y la compara con una tabla de respuestas esperadas para cada rol. Una ruta nueva sin una línea hace fallar la prueba, y la revisión muestra la línea que alguien escribió. Esa tabla debe venir de las reglas del negocio, no de una copia de lo que el servicio responde hoy.

Esto cubre quién puede usar la ruta. No cubre de quién es el registro. Para eso, les doy a las rutas solo funciones que ya reciben a la persona, y pruebo con dos clientes. Para cien rutas viejas, empezaría avisando sin rechazar, y cerraría grupo por grupo.

**Rúbrica**

- Cambia el valor por defecto, para que olvidar signifique rechazar.
- Tiene una prueba que encuentra una ruta sin regla.
- Separa la regla de la ruta del dueño del registro.
- Tiene una forma de llegar a las rutas viejas sin parar el servicio.

**Lecciones:** [Probar cada rol](../../../modules/m04/testing-every-role/README.es.md), [Un solo lugar para decidir](../../../modules/m04/one-place-to-decide/README.es.md)

## Pregunta 17

**Un paquete que usas tiene un fallo crítico, pero tu código nunca llama a la parte afectada. ¿Qué haces?**

"Nunca llama" es una afirmación, así que primero pido su prueba. Leo el aviso para saber qué función está afectada y qué entrada necesita. Después busco en nuestro código, y también en los otros paquetes, porque uno de ellos puede llamarla por nosotros. Por ejemplo, un fallo en el lector de imágenes TIFF: solo aceptamos PNG, pero ¿la biblioteca elige el lector por nuestra configuración o por el contenido del archivo? Esa diferencia lo decide todo, así que lo pruebo con un archivo inofensivo.

Si se puede alcanzar, es una corrección urgente. Si no, bajo la urgencia y no cierro el tema. La actualización entra en el trabajo normal de la semana, porque un cambio pequeño hoy es más barato que uno grande el día en que alguien empiece a usar esa parte. Si la actualización rompe algo, escribo por qué no estamos afectados, quién lo comprobó, y una fecha para mirar otra vez. Una prueba que falla si se acepta TIFF mantiene verdadera la razón.

**Rúbrica**

- Pide evidencia del alcance, incluidas las llamadas hechas por otros paquetes.
- Baja la urgencia sin cerrar el tema.
- Registra la razón, el responsable y una fecha para mirar otra vez.
- Compara el costo de actualizar ahora con el de actualizar después.

**Lecciones:** [Paquetes de los que dependes](../../../modules/m08/packages-you-depend-on/README.es.md), [Una lista de componentes](../../../modules/m08/a-list-of-components/README.es.md)

## Pregunta 18

**Una persona desconocida escribe que encontró un fallo serio en tu producto. ¿Cómo conduces los próximos días?**

El mismo día, una persona responde: gracias, lo recibimos, esta es la referencia, y escribiremos otra vez en cierta fecha. El silencio es lo que convierte a quien ayuda en una publicación abierta.

Después alguien técnico repite el caso en un entorno de prueba. Supón que el informe dice que la aplicación de un gimnasio muestra el plan de cualquier miembro. Si es verdad, mido el alcance, busco en los logs a otros que hicieron lo mismo, y decido por el riesgo si cerramos la función hasta la corrección. Eso va separado de la conversación, así que la corrección no la espera.

La persona recibe la verdad en cada etapa: confirmado o no, una fecha para la corrección, un pedido de esperar antes de publicar, y al final una prueba de la corrección y el crédito, si lo quiere. Si se vieron datos de miembros, los abogados y la dirección entran temprano, porque puede haber un deber de avisar.

Y después de todo, busco el mismo fallo en otros lugares.

**Rúbrica**

- Responde rápido, con respeto y con una fecha.
- Confirma el fallo de forma segura, y busca uso pasado en los logs.
- Decide la contención por el riesgo, aparte de la conversación.
- Acuerda la publicación y el crédito, y llama al área legal cuando se vieron datos.

**Lecciones:** [Recibir el aviso de un fallo](../../../modules/m08/receiving-a-report/README.es.md), [Permiso y límites](../../../modules/m00/permission-and-limits/README.es.md)

## Pregunta 19

**¿Cuándo una segunda comprobación es una buena defensa en profundidad, y cuándo es solo la misma regla escrita dos veces?**

Hago una pregunta: ¿qué error haría fallar a las dos juntas? Si la respuesta es "el mismo", es una copia. Si fallan por razones diferentes, es profundidad.

En un sistema de facturas, imagina que la ruta, el servicio y la consulta tienen, cada uno, un `if` que dice qué contador ve qué empresa. Tres copias de una idea. Cuando la regla cambia, alguien actualiza dos, y ahora hay una diferencia que nadie sabe explicar.

Escribiría la regla una vez, cerca de los datos. Para la profundidad, añado cosas de otra naturaleza: el usuario de la base de datos que atiende la página no puede borrar facturas, la exportación tiene un límite de líneas, y una alerta suena cuando una cuenta abre doscientas empresas. Ninguna conoce la regla del contador. Solo hacen su fallo más pequeño o visible.

Cada capa también cuesta lectura y mantenimiento, así que pregunto qué habría impedido en un caso real. Para un riesgo bajo, una buena comprobación con una prueba basta.

**Rúbrica**

- Usa el fallo independiente como criterio.
- Muestra cómo las copias de una regla se vuelven diferentes con el tiempo.
- Da capas de otra naturaleza: menos poder, límites o alertas.
- Compara el costo de cada capa con el riesgo.

**Lecciones:** [Un solo lugar para decidir](../../../modules/m04/one-place-to-decide/README.es.md), [Política de contenido (CSP)](../../../modules/m05/content-security-policy/README.es.md)

## Pregunta 20

**El servicio que decide los permisos está caído. ¿Los otros servicios rechazan a todos o dejan pasar a todos?**

Mi valor por defecto es rechazar, y lo decido acción por acción, junto con el negocio, antes de que llegue ese día. Un sistema que se abre cuando la comprobación falla le da al atacante un objetivo: hacer fallar la comprobación.

Pero rechazar también hace daño, y a veces a personas. En un hospital, una médica sin las alergias de un paciente es un peligro real. Ahí diseñaría un acceso de emergencia: solo lectura, para quien ya tiene un login válido, con un motivo escrito, un registro fuerte y una revisión al día siguiente. En el mismo hospital, cambiar una dosis o exportar una lista todavía espera.

Los servicios pueden guardar la última decisión unos minutos. El costo es que un permiso retirado ahora todavía funciona durante ese tiempo, así que alguien debe aceptar el número.

También compruebo que el rechazo sea honesto: un 503 que dice "prueba otra vez", y no un 403, y una alerta que suena enseguida. Después apago el servicio en una prueba, porque en el código que nadie ejecuta es donde se abre la puerta.

**Rúbrica**

- Toma el rechazo como valor por defecto, y explica por qué.
- Separa las acciones por el daño de abrir y de cerrar.
- Diseña una excepción con límites, registro y revisión.
- Nombra el costo de guardar decisiones viejas, y prueba la caída.

**Lecciones:** [Fallar de forma segura](../../../modules/m07/failing-safely/README.es.md), [Ordenar por riesgo](../../../modules/m01/ordering-by-risk/README.es.md)

## Pregunta 21

**Muchos clientes comparten una base de datos. ¿Dónde pones la separación entre ellos: en el código, en la base de datos o en bases separadas?**

Los comparo por un accidente: alguien olvida el filtro del cliente. Con la regla en una capa del código, el accidente es más difícil, pero un informe escrito directo en SQL pasa por el lado. Con filas protegidas por la base de datos, el filtro olvidado no devuelve nada. Con bases separadas, la consulta ni siquiera alcanza las otras.

La regla en la base de datos necesita la identidad del cliente en cada conexión, y las conexiones se reutilizan, así que una identidad que quedó de la última petición es un fallo nuevo. En PostgreSQL, el dueño de la tabla normalmente pasa por encima de las políticas, así que la aplicación usa otro usuario. Las bases separadas multiplican migraciones, copias de seguridad y precio.

Para un producto para tiendas pequeñas, empiezo con una capa en el código y una prueba con dos clientes para cada función, y añado la protección de la base de datos en las tablas que más duelen. Para pocos hospitales grandes, con contratos que lo piden, separo. Copias de seguridad, cachés, búsqueda y exportaciones necesitan la misma separación.

**Rúbrica**

- Compara las opciones por lo que pasa cuando alguien se equivoca.
- Nombra un costo real o una trampa de cada opción.
- Elige para un caso concreto, con el riesgo y el número de clientes.
- Recuerda las copias fuera de la base de datos.

**Lecciones:** [Separar las empresas](../../../modules/m04/separating-companies/README.es.md), [Probar cada rol](../../../modules/m04/testing-every-role/README.es.md)

## Pregunta 22

**La dirección pregunta cómo sabes que la seguridad del producto está mejorando. ¿Qué medidas muestras, y cuáles rechazas?**

Empiezo diciendo que ningún número muestra que un producto es seguro. Los números muestran si reaccionamos bien y si repetimos nuestros errores, y eso ya vale una página.

Rechazo el conteo de hallazgos como meta. En mi ejemplo, un equipo que vende seguros activó una herramienta nueva y pasó de 12 a 90. Nada empeoró, solo empezamos a ver. Si prometo menos hallazgos, el camino fácil es mirar menos.

Muestro cuatro cosas. El tiempo entre saber de un fallo serio y tener la corrección en producción. Cuántos serios pasaron la fecha que aceptamos, con el nombre de quien la aceptó. Qué fallos volvieron, o aparecieron en otro lugar con la misma causa. Y cuánto de la parte crítica, como login, pago y documentos, tiene un modelo de amenazas y pruebas de permiso que corrieron este mes.

Con cada número va una decisión que necesito, como dos semanas para el servicio viejo de documentos.

**Rúbrica**

- Dice que ningún número demuestra que el producto es seguro.
- Explica cómo un conteo de hallazgos puede engañar.
- Elige medidas de reacción, repetición y cobertura de la parte crítica.
- Une cada medida a una decisión.

**Lecciones:** [Comprobaciones de seguridad en el pipeline](../../../modules/m08/security-checks-in-the-pipeline/README.es.md), [Mantener el modelo al día](../../../modules/m01/keeping-the-model-alive/README.es.md)

## Pregunta 23

**El equipo de producto quiere guardar todo dato de los clientes para siempre, porque puede ser útil. ¿Cómo lo discutes?**

Pregunto qué pregunta quieren responder, porque normalmente necesita mucho menos que todo. Y traigo el otro lado de la cuenta: lo que guardamos puede ser copiado, pedido por un tribunal, o enviado a la persona equivocada.

En una aplicación de bicicletas, querían todas las rutas de cada persona, para siempre, para planear estaciones nuevas. Una ruta muestra dónde vive alguien y a qué hora la casa está vacía. Para las estaciones, bastaba guardar el conteo de viajes por zona y hora, y la ruta exacta por treinta días, para reclamos. Quitar el nombre no basta aquí, porque el comienzo y el fin del viaje apuntan a la persona.

Entonces propongo una tabla: cada dato, su propósito, quién lo lee, y cuándo termina. El borrado es una tarea que corre y que probamos, e incluye las copias en informes y copias de seguridad. Algunos datos deben quedarse, como las facturas, y ahí pregunto al área legal, porque depende del país.

**Rúbrica**

- Empieza por la pregunta que los datos deberían responder.
- Muestra el daño concreto de guardar, y ofrece menos detalle o menos tiempo.
- Dice por qué quitar el nombre puede no bastar.
- Hace real el borrado, con copias, pruebas y excepciones legales.

**Lecciones:** [Guardar menos datos personales](../../../modules/m06/keeping-less-personal-data/README.es.md), [Qué vale la pena proteger](../../../modules/m01/what-is-worth-protecting/README.es.md)

## Pregunta 24

**Una empresa asociada necesita leer datos de tus clientes por una API. ¿Qué decides antes de entregar la primera clave?**

Trato al socio como alguien que puede ser invadido un día, aunque confíe en las personas. Entonces la pregunta es qué conseguiría un atacante con esa clave, y qué tan rápido podríamos detenerlo.

Digamos que una clínica de animales envía registros de vacunas a una aseguradora. Primero, los datos: solo los animales asegurados ahí, solo las vacunas, y no la dirección del dueño. Ese límite vive de nuestro lado, atado a la clave. Después, el cliente: alguien debe aceptar que se comparta, y dejar la aseguradora debe cerrarlo.

Luego la propia clave. Una para cada socio y cada entorno, guardada por nosotros solo como hash, con una forma de tener dos al mismo tiempo, para que el cambio no pare el servicio. Probamos ese cambio antes de necesitarlo. Solo lectura, con un límite de peticiones y una alerta para un volumen extraño.

Y las personas: quién recibe la llamada de noche, de los dos lados, qué tan pronto nos avisan de un incidente, y qué borran al final del contrato.

**Rúbrica**

- Empieza por lo que abriría una clave robada.
- Limita los datos del propio lado, por cliente y por campo.
- Planea la vida de la clave: una para cada socio, un cambio sin parada, un fin.
- Incluye alertas, contactos y qué pasa al final del contrato.

**Lecciones:** [Cambiar una clave en uso](../../../modules/m06/changing-a-key-in-use/README.es.md), [Fronteras de confianza](../../../modules/m01/trust-boundaries/README.es.md)

---

[Guía](../../../docs/localized/README.es.md) · [Volver a los enunciados](../../../interviews/questions/README.es.md)

# Simulacro de entrevista Mid-level: respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Etapa 1: Modelo de amenazas en la pizarra

Dos preguntas primero: ¿los videos muestran estudiantes, y algunos son niños? Supongo que sí a las dos, y eso lo cambia todo, porque el activo pasa a ser la imagen y la voz de personas, y no la clase.

Dibujo tres personas afuera: el docente con login, el estudiante solo con un enlace, y cualquiera que reciba ese enlace de otra persona. Adentro están nuestro servicio, una tabla de enlaces y el lugar de los videos. La frontera que me interesa es el enlace, porque ahí es la única prueba.

Entonces hago las seis preguntas ahí. Alguien adivina un enlace. Alguien lo reenvía a un grupo, y eso va a pasar. Un docente comparte el video de otra escuela cambiando un número en la petición. Un estudiante guarda el archivo después de que terminó el enlace. Alguien abre el mismo video mil veces, y nosotros pagamos el tráfico. Una escuela pregunta quién lo vio, y no tenemos registro.

Mis tres primeras son el video de otra escuela, el enlace reenviado y el enlace que nadie puede cancelar. La primera necesita solo un login y afecta a todas las escuelas. La segunda es probable, y no podemos impedirla por completo, así que se lo digo a las escuelas en vez de esconderlo.

Mis requisitos: un docente que pide un enlace de un video de otra escuela recibe 404, y no se crea ningún enlace. Un enlace tiene 256 bits aleatorios, solo se guarda su hash, y termina en 7 días, un número que decide la escuela. El docente cancela un enlace, y la siguiente petición para abrirlo se rechaza. La página no aparece en buscadores y no envía su dirección a otros sitios. Y el uso normal: un estudiante con un enlace bueno ve el video sin cuenta.

Lo que acepto, con la firma de quien responde por el producto: una persona que puede ver un video puede grabar la pantalla. Para clases con niños, propondría cuentas en lugar de enlaces.

**Rúbrica**

- Pregunta quién aparece en los videos, y nombra el activo antes de los ataques
- Dibuja las personas, los almacenes y la frontera donde el enlace es la única prueba
- Escribe amenazas con alguien, una acción y una pérdida, también de un docente con login
- Las ordena con un motivo, y dice cuál queda y quién la acepta
- Tiene requisitos que una prueba puede demostrar falsos, uno de ellos para el uso normal

## Etapa 2: Revisa este diff

Empiezo por las pruebas, porque el verde dice poco cuando una prueba se fue. La que desapareció decía que un miembro no reembolsa la reserva de otra persona. Y el primer cambio lo explica: `find_own_booking` se volvió una búsqueda solo por número. Cualquier miembro ahora reembolsa cualquier reserva. Esto bloquea.

El segundo punto que bloquea es el monto. Viene del cuerpo, y nadie lo compara con lo que se pagó. El banco tal vez rechace un valor mayor, pero la regla es nuestra: de 1 centavo a lo que se pagó menos lo que ya volvió. Con reembolsos parciales, la columna `refunded` con 0 o 1 tampoco alcanza, porque después de 10 de 80 nadie puede devolver el resto. El diseño necesita una tabla con cada reembolso.

Tercero, `verify=False`. El error decía que el cliente no confía en el certificado del nuevo servidor, y esa línea acepta cualquier servidor en el medio, que puede leer el pago y responder "hecho". Le preguntaría al banco qué autoridad lo firmó y cargaría esa.

Cuarto, el `except`. Cuando el banco no responde, escribimos una línea en el log y marcamos la reserva como reembolsada, así que el cliente nunca recibe el dinero. Una respuesta 400 o 500 tampoco es una excepción, y nadie mira el estado. Y después de un timeout, no sabemos si el banco lo hizo. Yo registraría el reembolso como pendiente, enviaría un identificador que no cambia, para que el banco no pague dos veces, y confirmaría después.

Quinto, dos peticiones juntas leen las dos `refunded` como 0. El cambio es el que debe decidir: actualizar solo mientras todavía es posible, mirar el número de filas y solo entonces llamar al banco.

Como sugerencias: una reserva que no existe ahora termina en un error 500, y este pull request tiene dos temas que yo separaría. Escribiría todo esto con una prueba corta para los dos primeros puntos y ofrecería sentarnos juntos, porque el error del certificado era un problema real, y mi colega necesita una salida hoy.

**Rúbrica**

- Nota la prueba que se quitó, y la conecta con la comprobación perdida del dueño
- Dice que el servidor debe comparar el monto con lo que se pagó y ya se devolvió
- Rechaza `verify=False`, y le da otro camino al colega
- Ve que una llamada fallida se guarda como reembolso, y habla de dos peticiones juntas
- Separa lo que bloquea de lo que es sugerencia, con un texto respetuoso

## Etapa 3: El sitio que se detiene a las nueve

Le diría a la dirección: "Por lo que vemos, no es un ataque. Es nuestro propio informe, abierto por veinte personas honestas en el mismo minuto. Pero muestra que una sola persona con login podría detener el servicio cualquier día, así que también lo tratamos como un problema de seguridad."

Los números coinciden. Ocho informes ocupan los ocho procesos por 40 segundos. Veinte informes necesitan tres rondas, así que por dos minutos nadie más consigue un proceso. Después la gente pulsa el botón otra vez, y cada pulsación pone un informe más en la fila. Eso explicaría los cinco minutos. Lo confirmaría antes de cambiar algo, con la hora y la dirección de cada petición de esa mañana.

Esta semana haría lo pequeño: como máximo dos informes al mismo tiempo, y quien llega después recibe 503 con `Retry-After` y una frase clara. El login vuelve a tener procesos. El costo es que alguien de coordinación espera, así que aviso antes a las escuelas.

Después, la causa. El informe de un mes cerrado no cambia, así que se puede calcular una vez, de madrugada, y guardarse para cada escuela. La petición solo entrega un archivo listo, después de preguntar si esa persona pertenece a esa escuela. Si tiene que correr en el momento, va a una fila fuera de la petición, uno por persona, y una segunda pulsación muestra el que ya está corriendo.

No empezaría con más procesos, porque eso solo mueve el número. Y un límite de peticiones por dirección no ve esto, ya que cada persona envió una o dos.

Para saber si funcionó, mido el tiempo del login en el próximo primer día y, antes de eso, una prueba pide veinte informes en nuestro ambiente de pruebas. También agregaría una alerta para cuando todos los procesos estén ocupados por más de unos segundos.

**Rúbrica**

- Usa los números para explicar por qué los demás se quedan sin proceso
- Responde a la dirección de forma simple, y dice que una sola persona podría causar lo mismo
- Tiene una acción pequeña para ahora, con su costo, y otra para la causa
- Explica por qué más procesos o un límite por dirección no lo resuelven
- Dice cómo confirmar la idea y cómo medir el resultado

## Etapa 4: Dónde está cada jugador

Empezaría por lo que necesitan, porque el descuento es una buena idea: avisar a quienes están cerca de una cancha que está vacía ahora. Para eso necesitamos saber dónde está la persona hoy, más o menos, y solo si ella quiere. No necesitamos dónde estuvo en marzo.

Después explico el costo con un ejemplo. Con un punto por minuto, quien lee esa tabla sabe dónde duerme, trabaja y va al médico una persona. Si alguien copia nuestra base de datos, hoy perdemos reservas. Con esa tabla, perdemos la vida de nuestros clientes. Un empleado curioso también alcanza. Ningún cifrado cambia eso por completo, porque nuestra propia aplicación tiene que leerla.

Propondría otra forma. La persona elige recibir las ofertas. El teléfono compara su lugar con la lista de canchas vacías, que el servidor envía a todos en la ciudad, y la ubicación nunca llega a nosotros. Si eso no funciona en algunos teléfonos, el servidor recibe el barrio, y no el punto exacto, lo usa para elegir la oferta y no guarda nada. Si queremos medir, contamos cuántas ofertas se volvieron reservas en cada cancha, sin nombres.

También hay leyes para los datos personales, como la LGPD en Brasil y el GDPR en Europa. Piden una finalidad clara y un final, y "puede ser útil" no es una finalidad. Llamaría a quien responde por esto en la empresa antes de escribir código, porque no trabajo en derecho.

Si la empresa todavía decide guardar la ubicación, la quiero por escrito: para qué, quién la lee, por cuántos días, la tarea que la borra, con una prueba, y cómo la persona la apaga. Y agregaría ese nuevo almacén a nuestro modelo de amenazas.

**Rúbrica**

- Encuentra la necesidad detrás del pedido, y no dice solo que no
- Explica el daño con un ejemplo concreto de una persona
- Propone un camino que recoge menos, o que no guarda nada
- Pide una finalidad, quién lo lee y un final que algún código aplique
- Sabe que existen leyes, y llama a la persona correcta sin hacer de abogado

**Lecciones:** [Encontrar amenazas con STRIDE](../../../../modules/m01/finding-threats-with-stride/README.es.md), [Requisitos de seguridad](../../../../modules/m01/security-requirements/README.es.md), [Revisar el control de acceso](../../../../modules/m04/reviewing-access-control/README.es.md), [Abusar de una regla de negocio](../../../../modules/m04/abusing-a-business-rule/README.es.md), [Comprobar el otro lado](../../../../modules/m06/checking-the-other-side/README.es.md), [Guardar menos datos personales](../../../../modules/m06/keeping-less-personal-data/README.es.md), [Límites para el trabajo costoso](../../../../modules/m07/limits-on-expensive-work/README.es.md), [Fallar de forma segura](../../../../modules/m07/failing-safely/README.es.md)

---

[Guía](../../../../docs/localized/README.es.md) · [Volver a los enunciados](../../../../interviews/mocks/mid/README.es.md)

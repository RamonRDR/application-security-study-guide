# M08: Respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Herramientas que leen código

1. Los cuatro son falsas alarmas, y cada una tiene su motivo:

| Función | Texto unido | Quién lo escribe |
|---|---|---|
| `find` | `self.rule` | Una de dos frases fijas, elegida por el rol |
| `search` | `self.rule` y `SORTS[sort]` | El visitante elige una clave, y el SQL de la clave está en el código |
| `_change` | `new`, `self.rule`, `condition` | Las dos funciones que la llaman, con textos fijos |
| `record_delivery` | `marks` | Solo signos de interrogación, tantos como los estados |

Los valores del visitante van siempre como parámetros. La etapa 1.0 tiene los mismos cuatro comentarios y este motivo en la docstring. Después de ellos, Bandit no encuentra nada en `app`.

2. Solo la segunda línea. La regla B105 busca nombres como `password`, `secret` y `token`, y `FEED_KEY` no es uno de ellos:

```text
>> Issue: [B105:hardcoded_password_string] Possible hardcoded password: 'practice-feed-key'
   Severity: Low   Confidence: Medium
   Location: ./try_names.py:2:13
```

El valor es el mismo, y el peligro también. La herramienta leyó el nombre.

3. Bandit no informa nada, y la inyección de SQL de M02 está de vuelta. El comentario decía "una persona comprobó esta línea", pero la línea cambió después. Trata un cambio en una línea con `nosec` como una línea nueva y revísala desde el principio. Lo que de verdad te protege es la prueba de M02, que ataca la búsqueda y falla con este cambio. Una buena respuesta ve la inyección, dice que la decisión vieja no cubre el código nuevo y nombra una protección que ejecuta el código. Borra la copia.

[Volver a la lección](../tools-that-read-code/README.es.md)

## Paquetes de los que dependes

1. Un ejemplo:

| Fallo | Qué necesita | Alcance en el portal |
|---|---|---|
| CVE-2026-53539, un formulario lleno de `;` tarda segundos | Cualquier formulario enviado por un visitante | Sí, y sin iniciar sesión: `/login` es un formulario. Nuestro límite de 5 MB no ayuda, porque basta con 1 MB |
| CVE-2026-53538, `;` separa campos | Otro sistema delante que comprueba el formulario de otra manera | Hoy no: no hay nada delante del portal |
| CVE-2026-53540, un tamaño negativo | Código que llama a `parse_form` directamente | No: el portal no la llama, y la descripción dice que Starlette y FastAPI tampoco |
| [CVE-2025-27516](https://github.com/advisories/GHSA-cpwx-vrp4-4pq7), una plantilla sale de la sandbox | Un visitante que escribe la plantilla | No: desde M02 el saludo es un texto, y las plantillas son archivos nuestros. En el prototipo, la respuesta sería sí |

El resultado más peligroso, ejecutar código, es el de la última línea, y aun así no es la primera que se corrige. El alcance decidió.

2. Primero `python-multipart`, hoy: una actualización a 0.0.31 o más nueva cierra los tres, y uno de ellos detiene el portal sin iniciar sesión. Después `jinja2` a 3.1.6, esta semana: ahora no tiene alcance, pero la actualización es pequeña, y alguien puede volver a usar una sandbox. Antes de cada una, lee la lista de cambios. Cambia un paquete, calcula los hashes de nuevo, ejecuta las pruebas y el verificador y audita otra vez. Una buena respuesta usa primero el alcance, separa las dos actualizaciones y tiene una prueba después de cada una.

3. pip lo rechaza (acortado):

```text
ERROR: THESE PACKAGES DO NOT MATCH THE HASHES FROM THE REQUIREMENTS FILE.
        Expected sha256 63cf8bbe7522de3bf65932fda1d9c2772064ffb3dae62d55932da54b31cb6c87
             Got        63cf8bbe7522de3bf65932fda1d9c2772064ffb3dae62d55932da54b31cb6c86
```

Responde solo a la primera pregunta: este no es el archivo que probamos. Aquí tú cambiaste la lista, y en un caso real alguien podría haber cambiado el archivo. No dice nada sobre fallos. Borra `changed.txt` y guarda `old-versions.txt` para la próxima lección.

[Volver a la lección](../packages-you-depend-on/README.es.md)

## Una lista de componentes

1. Las respuestas del programa, con las versiones de esta guía:

```text
sbom-1.0.json: starlette 1.11.2, OLDER than 1.11.10
sbom-1.0.json: typing_extensions 4.16.0, not older than 4.9
sbom-1.0.json: h11 0.16.0, not older than 0.16.0
```

Como textos, las dos primeras saldrían mal: "1.11.2" va después de "1.11.10", porque 2 va después de 1, y "4.16.0" va antes de "4.9". El primer error es el peligroso, porque dice que estás a salvo. En la tercera, "antes de 0.16.0" no incluye 0.16.0.

2. Responde `sqlite is not in the list`. Eso quiere decir "no lo sé", y no "no lo tienes": SQLite vino con Python, y no de `runtime.txt`. Pregunta a Python en el equipo donde funciona el portal. En el nuestro era la 3.45.1:

```bash
python -c "import sqlite3; print(sqlite3.sqlite_version)"
```

3. Un ejemplo: "El portal en uso hoy no tiene este fallo. Una versión vieja tiene el paquete con el fallo, y estamos comprobando si alguien todavía la usa. El fallo solo importa donde los visitantes pueden escribir plantillas de página, y el portal no lo permite desde la etapa 0.2. Confirmo el lunes a las 10:00." Una buena respuesta empieza por la conclusión, separa las versiones, dice qué no se sabe todavía y tiene una hora para la próxima noticia.

[Volver a la lección](../a-list-of-components/README.es.md)

## Comprobaciones de seguridad en el pipeline

1. Un ejemplo:

- (a) Detiene. Depende del cambio, y una página sin regla es siempre un problema real.
- (b) Detiene. Quien hizo el cambio puede sacar la clave antes de que otros la copien, y también tiene que cambiar la clave. Si da muchas falsas alarmas, ajusta la regla antes.
- (c) Queda fuera. Un número no dice qué hacer, y la gente aprende a mejorar el número.
- (d) Detiene. Un archivo diferente nunca es un detalle.
- (e) Informa, una vez por noche, solo contra tu propia copia de prueba. Es demasiado lento para cada cambio. Quien está de guardia esa semana lo lee por la mañana.
- (f) Informa, o se apaga con un motivo escrito. Si detiene, la gente escribe `nosec` sin leer, también en el décimo aviso, que era correcto.

2. Hoy, lee los hallazgos y decide cada uno, como en [Paquetes de los que dependes](../packages-you-depend-on/README.es.md): actualiza lo que tiene alcance y, para lo que espera, usa `--ignore-vuln` con el ID y escribe al lado el motivo, el responsable y una fecha para volver a mirar. Ahora el job está verde, y el próximo rojo significa algo nuevo. Después de hoy, una persona por semana recibe el resultado, con un plazo de, por ejemplo, dos días hábiles.

Hacerlo obligatorio detendría cambios que no tienen nada que ver con el paquete, y alguien lo apagaría el primer día urgente. Borrarlo esconde el problema. Una buena respuesta primero vacía la lista, entrega el resultado a una persona y mantiene la excepción con una fecha.

[Volver a la lección](../security-checks-in-the-pipeline/README.es.md)

## Eventos que merecen una alerta

1. Un ejemplo:

| Caso | Decisión | Primera acción |
|---|---|---|
| (a) | Evento | |
| (b) | Evento, y una carta a Ana estaría bien | |
| (c) | Ningún registro: pasa todo el día en cualquier equipo | |
| (d) | Evento y alerta | Preguntar al transportista si su clave cambió |
| (e) | Evento, para responder "¿quién aprobó esto?" | |
| (f) | Evento y alerta | Llamar a Bruno y terminar las sesiones |

2. Cinco eventos `login_refused`, uno `login_blocked` y `0 alert(s)`. Nadie entró, y el límite de M03 hizo su trabajo, así que nadie tiene que despertarse. Dos opiniones son defendibles: esto está bien, o un inicio de sesión bloqueado debería avisar a Bruno con una carta. Lo que no es una buena respuesta es una alerta por cada bloqueo: la gente olvida la contraseña todos los lunes.

3. Por ejemplo: "una dirección fue rechazada para 5 o más personas distintas en un día". El atacante de los 11 minutos aparece después de una hora, más o menos. También acusa a una oficina donde muchos empleados comparten una dirección, el día después de un feriado. Un total por día para un nombre también funciona, y acusa a la persona que olvidó la contraseña. Una buena respuesta cambia la ventana o la clave de la cuenta, nombra una falsa alarma y dice qué comprueba el lector para distinguir una de otra, por ejemplo si antes se aceptó un inicio de sesión de esa dirección.

[Volver a la lección](../events-worth-an-alert/README.es.md)

## Recibir el aviso de un fallo

1. En la etapa 0.3, Ana ve "Vale Verde: Wooden pallets, 48000 cents, approved". El aviso es correcto. Es el fallo `order-of-another-company`, corregido en 0.4. En `my-stockgate`, la respuesta es 404, y el log tiene un evento `request_refused` con el pedido 3.

2. Un ejemplo de la primera respuesta: "Hola, Elisa. Gracias por escribir y por detenerte en el primer pedido. Tu aviso tiene el número 12. Una persona lo está comprobando ahora, y tendrás noticias nuestras a más tardar el martes. Por favor, no pruebes otros pedidos y no guardes el precio que viste. ¿Es esta la mejor dirección para hablar contigo?"

Y de la tercera: "Repetimos lo que describiste. Lo consideramos grave, porque cualquier proveedor podría leer los precios de otro solo con iniciar sesión. La corrección está lista en la versión 0.4, y la instalaremos mañana por la noche. También estamos comprobando si alguien lo usó antes. Cuando esté en uso, volveremos a escribir. ¿Quieres tu nombre en nuestros agradecimientos?"

Un buen par de respuestas agradece, tiene un número y una fecha, da el motivo de la gravedad y no culpa a Elisa por haber visto el pedido. Tampoco promete lo que mostrarán los logs: la versión 0.3 no tiene ningún evento de esto, así que Nortefrio quizá nunca sepa quién más miró.

3. No es un fallo. El encabezado está obsoleto y podía crear fallos en navegadores antiguos, y el aviso no muestra nada que un atacante pudiera hacer. Un ejemplo: "Gracias por el aviso. No enviamos `X-XSS-Protection` a propósito, porque está obsoleto, y sin él nadie gana nada. Cerramos este caso. Si tienes pasos que muestren un script funcionando en el portal, envíalos y lo abrimos de nuevo enseguida. No pagamos por avisos. Nuestra página dice lo que ofrecemos."

No agregues "nuestras páginas son seguras contra scripts". En la versión 0.3 es falso: los comentarios ejecutan scripts hasta la 0.5. Una buena respuesta explica por qué este encabezado no cambia nada, deja la puerta abierta para pasos reales, responde sobre el dinero sin enojo y no promete nada que no comprobaste.

[Volver a la lección](../receiving-a-report/README.es.md)

## Responder a un incidente

1. La lista de horas:

| Hora (UTC) | Qué pasó | Fuente |
|---|---|---|
| 02:11:04 a 02:16:39 | 203.0.113.50 recibe 12 rechazos, para seis personas y para nombres que no existen | Log |
| 02:17:12 | Entra como Bruno | Log |
| 02:18:30 a 02:19:31 | Pide seis pedidos que no son de Vale Verde, y se le rechaza | Log |
| 02:20:15 | Se le rechaza la página de los empleados | Log |
| 02:24:40 | Activa un segundo factor en la cuenta | Log |
| 08:29:14 a 08:32:10 | Bruno, desde la dirección de siempre, es rechazado cinco veces y después bloqueado | Log |
| 08:40 | Bruno llama a Carla | Carla |
| 09:14:26 | Carla aprueba el pedido 23 por 5100 | Log |
| 09:20 | Alguien abre el log por primera vez | Tú |

Tres alertas son un solo incidente: la dirección, el inicio de sesión de Bruno y los pedidos. Elena es una falsa alarma: los cuatro rechazos y el inicio de sesión vinieron de 192.0.2.77, la misma dirección del día anterior, y la dirección extraña solo tiene un rechazo con ese nombre. Es una evidencia fuerte, y no una prueba, así que pregunta a Elena de todos modos. Toma una llamada.

2. Primero copia `data/events` y la base de datos, como muestra el plan. Después cierra la cuenta en una transacción: las sesiones, los códigos de recuperación, la contraseña y el segundo factor.

```sql
BEGIN IMMEDIATE;
DELETE FROM sessions WHERE person = (SELECT id FROM people WHERE name = 'bruno');
DELETE FROM reset_codes WHERE person = (SELECT id FROM people WHERE name = 'bruno');
UPDATE people SET password = 'scrypt$14$8$5$00$00', second_factor = NULL, new_second_factor = NULL
    WHERE name = 'bruno';
COMMIT;
```

El valor nuevo tiene la forma de un hash, y ninguna contraseña lo produce. Si solo terminas las sesiones, el atacante entra de nuevo con la misma contraseña. Y el segundo factor es suyo: es lo que mantiene afuera al verdadero Bruno, incluso con una contraseña nueva. Probamos estos comandos en una copia de los datos: la sesión vieja y la contraseña correcta fueron rechazadas. Después detén el pago del pedido 23 y llama a Bruno a un número del contrato. El resto del portal puede seguir abierto, porque los rechazos muestran que los límites entre empresas funcionaron.

3. Un ejemplo:

- **Demostrado:** esa dirección entró como Bruno, fue rechazada en seis pedidos y en la página de los empleados y activó un segundo factor. El precio del pedido 23 cambió entre la copia de seguridad y la aprobación.
- **Probable:** el atacante adivinó la contraseña, porque funcionó en el quinto intento para ese nombre. El atacante cambió el precio. El atacante leyó los pedidos 34 y 37, porque los números saltan de 33 a 35 y de 36 a 38, y un pedido permitido no deja evento.
- **Lo que el log no puede decir:** quién es la persona, qué pedidos, documentos y comentarios de Vale Verde se leyeron, quién cambió el precio y si se cambió el teléfono del perfil. `approve` llama a `record`, y `change_price` y `change_profile` no lo llaman, tampoco en la etapa 1.0.

4. Un ejemplo del informe. Los responsables son roles, y las fechas son del caso inventado.

**Resumen.** El 11 de junio, desde las 02:17 hasta la contención a las 09:25, alguien usó la cuenta de un proveedor, Vale Verde. Los datos de esta empresa se podían leer. El precio de un pedido se cambió, y la aprobación ocurrió antes de que lo notáramos. El pago se detuvo. No encontramos acceso a los pedidos de otras empresas, y los intentos que muestra el log fueron rechazados.

**Horas.** La tabla del punto 1.

**Causa.** El portal aceptó una contraseña que se podía encontrar en cinco intentos, y la contraseña sola bastaba para entrar. El límite de intentos es por nombre y dirección, así que una dirección podía probar con muchas personas.

**Qué ayudó.** Los rechazos tenían nombre, dirección y pedido. Las reglas entre empresas resistieron. Bruno llamó pronto.

**Qué retrasó.** La alerta se podía leer a las 02:17, y nadie la ejecutó hasta las 09:20. Después de la llamada pasaron 40 minutos, porque no había una regla de abrir el log cuando un proveedor no puede entrar. El cambio de un precio no deja evento.

| Acción | Responsable | Fecha |
|---|---|---|
| Ejecutar las alertas cada 10 minutos y llamar a quien está de guardia | Operaciones | 15 de junio |
| Registrar el cambio de un precio y de un perfil, con una prueba | Desarrollo | 17 de junio |
| Limitar los rechazos de una dirección para todos los nombres juntos | Desarrollo | 24 de junio |
| Pedir a todos los proveedores que activen el segundo factor | Contacto | 30 de junio |

Un buen informe se puede comprobar, hora por hora. Dice lo que no se sabe, tiene una causa en el sistema y no en una persona, y cada acción habría evitado o acortado este incidente. "Tener más cuidado" no es una acción.

5. El verificador ataca los 22 fallos y usa el portal:

```text
22 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

Las diferencias con la etapa 1.0 deben ser pequeñas: el número de la versión, comentarios y lo que hiciste a tu manera. Vuelve a mirar la lista. Los 22 fallos tenían solo cinco causas:

| Causa | Fallos | Dónde |
|---|---|---|
| Los datos se convirtieron en código | 3 | SQL, plantilla, script en un comentario |
| Nadie preguntó "¿puede esta persona hacer esto ahora?" | 6 | Pedidos, página de los empleados, rol, precio, formularios y marcos de otro sitio |
| Lo que abre una puerta se podía adivinar, copiar o conservar | 7 | Contraseñas, sesiones, cookie, código de recuperación, hash, clave |
| Algo de afuera se usó sin comprobarlo | 4 | Nombre y contenido de un archivo, dirección, aviso |
| Lo supieron las personas equivocadas, o nadie | 2 | Error con detalles, ataque sin rastro |

Estos son los fallos que la guía plantó. El verificador conoce estos y ningún otro, así que su cero no dice que tu portal sea seguro. En el próximo sistema, empieza por las cinco causas, y no por la lista.

[Volver a la lección](../responding-to-an-incident/README.es.md)

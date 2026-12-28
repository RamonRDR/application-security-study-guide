# Simulacro de entrevista Senior: respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Etapa 1: Entregar con un fallo conocido

Primero les agradezco que lo traigan hoy, porque quiero que el próximo equipo haga lo mismo. Después pido hechos, no opiniones. ¿Cómo se hace el enlace? Si el número es 1, 2, 3, cualquiera lee todos los resultados, y no hay discusión. Si tiene 256 bits aleatorios, el peligro es un enlace reenviado, que queda en un historial o en un log. ¿La página funciona sin la descarga? ¿De cuánto es la multa? ¿Cuánto tarda la corrección de verdad?

Después separo las opciones, porque "entregar o no" casi nunca es la única elección. Una: entregar mañana sin la descarga, y el hospital recibe el archivo por el camino que usa hoy. Dos: entregar con una protección pequeña que cabe en un día, que es pedir el login en la descarga, ya que la página tiene uno. Tres: entregar como está, con una firma. Cuatro: retrasar.

Defendería la segunda si el equipo puede terminarla hoy con dos pruebas: una persona desconocida es rechazada, y el hospital correcto todavía descarga. Si no puede, defiendo la primera. Un examen que leyó una persona desconocida no se puede hacer volver, y una multa se puede pagar. Esa es la comparación que le mostraría a la dirección.

No apruebo la tercera, y tampoco me toca aprobarla. El riesgo es de quien responde por el producto y por los datos. Si esa persona quiere aceptarlo, escribo una página: qué puede pasar, a quién, por cuánto tiempo, qué lo reduce, quién firma y la fecha en que termina. Con datos de salud, quien responde por la privacidad también la lee. En mi experiencia, la página cambia la conversación, porque "en el próximo sprint" no tiene dueño, y una página sí.

Me quedaría con el equipo esta tarde. Y la semana siguiente preguntaría, sin culpar a nadie, por qué lo encontramos un día antes: probablemente nadie preguntó quién puede abrir esa dirección cuando se diseñó la página.

**Rúbrica**

- Pregunta los hechos que cambian el riesgo, como la forma de crear el enlace
- Encuentra opciones entre entregar todo y retrasar todo
- Toma una posición, y compara una pérdida que se puede deshacer con una que no
- Sabe quién puede aceptar el riesgo, y pide un nombre, un motivo y una fecha
- Agradece al equipo, y después busca la causa en el proceso

## Etapa 2: Una clave en un repositorio público

Respondo en el primer minuto: "Gracias por avisarme enseguida. Todavía no está resuelto, y lo resolvemos juntos. Por favor, no cambies más el repositorio por ahora." Si esa persona es castigada, la próxima clave queda escondida.

El archivo sigue en el historial, y estuvo público tres días. Trato la clave como conocida por personas desconocidas, sin esperar una prueba.

Abro un incidente con una persona que anota las horas. Después, dos preguntas: ¿qué puede hacer esa clave, y quién la usa? Supongamos que envía y también lee resultados, y que dos de nuestros servicios la usan. En un cambio planeado aceptaría las dos claves algunos días. Aquí no, porque la anterior está en manos de cualquiera. Creo una clave nueva, la pongo en los dos servicios y rechazo la anterior, en ese orden si toma minutos. Si toma horas, rechazo primero la anterior. Los hospitales van a esperar resultados, así que hablo con quien está de guardia en el laboratorio, y los resultados urgentes van por teléfono.

Al mismo tiempo, alguien copia los logs del servicio desde el martes, antes de que algo los borre. Buscamos usos de la clave desde direcciones que no son nuestras. Si una persona desconocida leyó resultados, es una filtración de datos de salud. Los plazos legales pueden estar corriendo ya, así que quien responde por la privacidad se suma hoy, y no el lunes. Si los logs no muestran nada, digo "no vimos ningún uso desde el martes, y nuestros logs tienen estos campos", y no "nadie la usó".

Después buscamos otras: otros archivos de ese repositorio, todo su historial y nuestro propio código, porque, si alguien tenía la clave en su casa, probablemente está en más lugares. Solo entonces discutimos el historial del repositorio. Reescribirlo es buena higiene, y ninguna copia vuelve.

La semana siguiente, las causas. ¿Por qué una persona tenía una clave de producción en una herramienta personal? Probablemente porque el ambiente de pruebas es difícil de usar. Mis acciones: una clave para cada servicio solo con lo que necesita, de vida corta donde podamos, una clave de pruebas para quienes desarrollan y una búsqueda de claves antes de que el código salga de la máquina. Cada una con responsable y fecha.

**Rúbrica**

- Rechaza la clave antes de cualquier trabajo con el historial, y explica por qué este cambio no tiene días de espera
- Pregunta qué abre la clave y quién depende de ella, y cuida a los hospitales
- Guarda los logs, busca usos desde el martes y no convierte el silencio en una prueba
- Llama el mismo día a quien responde por los datos personales
- Protege a quien avisó, y termina con causas que tienen responsable y fecha

## Etapa 3: Lee esta política

Leo `default` primero, porque decide todo lo que las otras líneas no dicen. Es `allow`. Entonces las listas de los roles no limitan a nadie: cuando `reception` escribe un resultado, ninguna línea lo menciona, y la respuesta es sí. El rol `intern`, sin ninguna línea, podría hacer todo mañana. Este archivo parece una política, y hoy es un comentario.

Después leo como si el valor por defecto ya fuera `deny`, para ver qué queda. `support` lee todo, también los resultados, y probablemente solo necesita las cuentas. `billing` lee resultados, y preguntaría por qué: para enviar un cobro, el nombre del examen puede alcanzar. `doctor` lee y escribe resultados, y nada aquí dice de qué pacientes. Una tabla de roles no puede decirlo, así que busco esa comprobación en el código. `nightly-report` puede hacer cualquier cosa, su clave es compartida, así que ningún log dice quién la usó, y nunca vence. La excepción no tiene el nombre de quien la aprobó ni un final, y el motivo dice "temporary".

El orden importa, porque `deny` mañana a las 9:00 puede detener un laboratorio. Hoy: el equipo espera con `intern`, o lo crea después del cambio. Pongo en el servicio un registro que dice "con deny, esto se rechazaría", con el rol y la acción y sin datos de pacientes. Si la clave del informe se compartió fuera del equipo, la cambio ahora.

En las próximas dos semanas, que deben incluir un fin de mes, leo ese registro con las personas que conocen el trabajo y escribo las líneas que de verdad faltan. No toda línea que aparece es una necesidad: algunas son el abuso que buscamos. Después, `deny` en el ambiente de pruebas, después en un laboratorio que lo aceptó, con una vuelta rápida, y después en todos.

Luego reparo el resto: una clave para el informe solo con lo que lee y con un final, la excepción quitada o firmada con una fecha, y `support` con una lista. Y agrego una prueba con una tabla escrita a mano, rol por acción, que falla cuando alguien cambia `default` o crea un rol sin decidir cada línea.

Mientras el valor por defecto siga abierto, cerraría el peor caso directamente en el código: solo `doctor` escribe un resultado.

**Rúbrica**

- Ve que `default` vuelve inútiles las listas, y dice qué podría hacer `intern`
- Cuestiona la lectura amplia de `support`, el servicio con todo y la excepción sin final
- Nota que un rol no dice de qué paciente, y busca esa comprobación en otro lugar
- Va a `deny` por etapas, observando primero y con una vuelta atrás
- Termina con una prueba independiente del archivo

## Etapa 4: Seis equipos, seis formas de comprobar

Tres equipos con el mismo error me dicen que el problema no es la atención de las personas. Nuestra plataforma hace fácil olvidar. Entonces mi objetivo para los 90 días es una frase: para leer un resultado, quien desarrolla tiene que decir para qué hospital, y olvidarlo da un error, y no datos.

En las dos primeras semanas solo mido. Con una persona de cada equipo, hago la lista de las direcciones que devuelven resultados, y escribimos dos pruebas para cada una: otro hospital recibe 404, y el correcto recibe sus datos. Eso me da las puertas abiertas, que los equipos reparan enseguida, y también la protección para el cambio que viene después.

Después elijo la forma con los equipos, y llevo dos opciones. Una es una biblioteca pequeña y común que entrega resultados solo por un objeto que conoce el hospital. Es fácil de probar, y un equipo todavía puede rodearla con su propia consulta. La otra es una regla en la propia base de datos, para cada fila. También cubre la consulta olvidada, pero es más difícil de entender cuando algo sale vacío, y las tareas de la madrugada necesitan un camino propio. Para 90 días, empezaría por la biblioteca y usaría la regla de la base de datos solo en la tabla de resultados, si una prueba en el primer mes muestra que podemos operarla.

Movería primero a dos equipos: el que tiene más tráfico y el que más está en desacuerdo conmigo, porque sus objeciones van a mejorar el diseño. El código de los demás se queda, con las pruebas alrededor. Para código nuevo, el pipeline rechaza una consulta directa a la tabla de resultados fuera de la biblioteca. Para el viejo, mantiene una lista que solo puede achicarse.

Dejo fuera: un servicio central de permisos, que sería un nuevo punto capaz de detener a todos, una reescritura del login y las otras tablas. Se lo digo a la dirección el primer día, con el motivo.

El día 90 muestro cuántas direcciones tienen las dos pruebas, cuántas pasan por el camino común y cuáles no, con responsable. Si no está terminado, al menos las puertas están probadas y la lista existe. Y alguien de cada equipo sabe mantenerlo, porque no debo ser la única persona.

**Rúbrica**

- Busca la causa en la plataforma, y no en el cuidado de las personas
- Encuentra y cierra primero las puertas abiertas, con pruebas para los dos lados
- Compara al menos dos diseños, con el costo de cada uno
- Dice qué queda fuera, y lo avisa temprano
- Evita casos nuevos por defecto, y muestra un resultado que se puede contar

## Etapa 5: "¿Estamos mejorando?"

Empiezo por la parte honesta: "340 no responde tu pregunta. Dice cuánto habla una herramienta. Si activamos una regla, sube a 600, y si la silenciamos, baja a 100, y en los dos casos nadie está más seguro."

Después digo lo que creo que se puede responder: ¿cerramos rápido lo que importa, dejamos de repetir los mismos errores, y notaríamos un ataque? Para cada una llevo algo que podemos contar.

Para la primera, el tiempo desde el día en que conocemos un fallo con alcance hasta que la reparación está en uso, con el caso más lento, y no solo el promedio. Para la segunda, las causas de los fallos del trimestre: si la comprobación del hospital faltó tres veces el año pasado y ninguna en este, esa es una mejora que puedo explicar. Agrego cuántas direcciones tienen las pruebas de permiso, porque es un hecho sobre nuestro código. Para la tercera, un ejercicio: dos veces por año, alguien ataca nuestro ambiente de pruebas con permiso, sin decirle el día a quien está de guardia, y medimos cuánto pasa hasta que alguien mira, y qué hace.

También mostraría los riesgos que aceptamos, con el nombre y la fecha de cada uno. Para la dirección, esa es la página más útil, porque las decisiones ahí son suyas.

Tengo cuidado con las metas. Si prometo menos hallazgos, las personas los van a cerrar sin leer. Si se juzga a un equipo por su número de incidentes, va a dejar de contarlos. En los primeros trimestres, los reportes pueden crecer porque las personas confían más en nosotros, así que lo digo antes de que pase.

Sobre los 340: usaría una semana con los equipos, decidiría qué tiene alcance, apagaría las reglas que casi siempre se equivocan y escribiría el motivo. Después de eso, un hallazgo nuevo significa algo.

Y termino con lo que no sé: "Ningún número demuestra que estamos seguros. Estos muestran si estamos aprendiendo, y dónde vale más la próxima hora de trabajo."

**Rúbrica**

- Explica por qué el número de hallazgos no responde la pregunta
- Elige pocas medidas, y cada una responde una pregunta de la dirección
- Muestra los riesgos aceptados, con responsable y fecha
- Dice cómo una medida se puede engañar o puede callar a las personas
- Tiene un plan para los 340, y no promete que el sistema es seguro

**Lecciones:** [Ordenar por riesgo](../../../../modules/m01/ordering-by-risk/README.es.md), [Un solo lugar para decidir](../../../../modules/m04/one-place-to-decide/README.es.md), [Probar cada rol](../../../../modules/m04/testing-every-role/README.es.md), [Separar las empresas](../../../../modules/m04/separating-companies/README.es.md), [Cambiar una clave en uso](../../../../modules/m06/changing-a-key-in-use/README.es.md), [Un secreto en el historial](../../../../modules/m06/a-secret-in-the-history/README.es.md), [Fallar de forma segura](../../../../modules/m07/failing-safely/README.es.md), [Comprobaciones de seguridad en el pipeline](../../../../modules/m08/security-checks-in-the-pipeline/README.es.md), [Responder a un incidente](../../../../modules/m08/responding-to-an-incident/README.es.md)

---

[Guía](../../../../docs/localized/README.es.md) · [Volver a los enunciados](../../../../interviews/mocks/senior/README.es.md)

# Recibir el aviso de un fallo

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Publicar cómo avisar de un fallo y responder a quien encontró uno

## Prerrequisitos

[Eventos que merecen una alerta](../events-worth-an-alert/README.es.md) y tu carpeta `my-stockgate`.

## Conceptos

Una persona desconocida encuentra un fallo en tu portal y quiere ayudar. Busca una dirección, solo encuentra el formulario de ventas, y nadie responde. Después de un mes publica el fallo, o se rinde, y el fallo sigue abierto. Muchos avisos se pierden porque nadie dijo adónde enviarlos.

Una página sobre avisos necesita cuatro partes:

- **Adónde escribir**, a un buzón que lee más de una persona.
- **Qué prometes**, en días que puedes cumplir. Un plazo corto que no cumples es peor que uno más largo.
- **Qué está permitido**, que es el alcance: cuentas propias, una prueba, ningún dato de otras personas, nada que haga lento el portal.
- **Buena fe.** Quien sigue la página no será demandado. Esta frase necesita la aprobación del área legal y de la dirección, porque una persona desarrolladora no puede prometerla sola.

Para que los programas y los investigadores encuentren la página, existe un pequeño archivo de texto, `security.txt`, definido en la [RFC 9116](https://datatracker.ietf.org/doc/html/rfc9116). Un sitio lo sirve por HTTPS en `/.well-known/security.txt`. `Contact` y `Expires` son obligatorios. La fecha existe porque una dirección vieja es peor que ninguna, y la RFC recomienda menos de un año. El archivo por sí solo no da permiso para probar: eso está en la política.

## Ejemplos

Copia la página de la etapa y léela. Para cada promesa, pregunta quién la cumpliría en un feriado:

```bash
cp ../application-security-study-guide/stockgate/1.0/SECURITY.md .
```

Este es un `security.txt` que la acompañaría. Es solo un ejemplo: la empresa es inventada, las direcciones no existen, y el portal de la práctica no sirve el archivo, porque nunca se publica:

```text
Contact: mailto:security@nortefrio.example
Expires: 2027-06-30T23:59:00Z
Preferred-Languages: pt, es, en
Canonical: https://portal.nortefrio.example/.well-known/security.txt
Policy: https://portal.nortefrio.example/security-policy
```

Cuando llega un aviso, responde en este orden:

1. **Lo recibimos.** Agradece, da un número y la fecha de la próxima noticia. Todavía no discutas si es verdad.
2. **Pudimos repetirlo, o no.** Repítelo en tu propia copia, nunca con los datos de una persona real. Si no funciona, haz una pregunta precisa.
3. **Qué tan grave es, y cuándo lo corregimos.** Da el motivo, con el impacto y la facilidad de M01.
4. **Está corregido.** Pregunta si la persona quiere su nombre en los agradecimientos y acuerden la fecha de publicación.

Cuando el fallo está en un producto que otras empresas instalan, también puede recibir un CVE, un número público que todos usan para hablar del mismo fallo. Viste algunos en [Paquetes de los que dependes](../packages-you-depend-on/README.es.md). Un portal que usa una sola empresa normalmente no necesita uno.

## Resultados esperados

Tienes una página con una dirección, promesas, un alcance y buena fe, y un orden de cuatro respuestas. Quien avisa sabe, cada día, qué viene después. Eso es lo que hace que la persona espere antes de publicar.

## Errores comunes

Responder primero con el área legal: una amenaza termina este aviso y todos los siguientes. Pedir un video, un formulario de tres páginas o un número de severidad antes de leer. Decir "no es un fallo" porque el texto es grosero o está mal escrito. Corregir en silencio, y que la persona lo descubra sola. Prometer dinero que nadie aprobó. Olvidar la fecha de `Expires`: pon su renovación en el calendario del equipo.

## Seguridad

Un aviso puede traer un archivo o un enlace que ataca a quien lo abre. Lee el texto primero y no ejecutes un programa que vino con él: escribe los pasos de nuevo por tu cuenta. Si el aviso tiene datos de otras personas, limita quién lo ve y bórralo cuando termine el caso. Y cuando eres tú quien encuentra un fallo, las reglas de [Permiso y límites](../../m00/permission-and-limits/README.es.md) valen para ti.

## Actividad guiada

Hoy llegaron dos avisos inventados. En esta historia, Nortefrio todavía usa la versión 0.3.

```text
REPORT 1
Hello. I work for Serra Azul and use the portal every week (/health says 0.3.0).
I typed /orders/3 in the address instead of /orders/1 and I saw an order of Vale Verde,
with its price. I stopped there and I did not open other numbers.
I have not told anyone. Elisa
```

```text
REPORT 2 - CRITICAL!!! CVSS 9.8
Your site is VULNERABLE. The header X-XSS-Protection is missing in /login, hackers can
take everything. I will publish in 24 hours. Send the payment for my work today.
```

1. Repite el aviso 1 en una copia de la etapa 0.3. Detén tu portal y, en la carpeta que tiene `my-stockgate` y el clon, con el entorno del portal activo, ejecuta los comandos de abajo. Entra como Ana, abre `/orders/3`, detenlo y borra la carpeta `reported`. Después intenta lo mismo en `my-stockgate`.
2. Escribe la primera y la tercera respuesta para Elisa.
3. Decide si el aviso 2 es un fallo. Viste este encabezado en [Encabezados con motivo](../../m05/headers-with-a-reason/README.es.md). Escribe una respuesta que cierre el caso con respeto.

```bash
cp -r application-security-study-guide/stockgate/0.3 reported
cd reported
python -m app
```

Compara con la [respuesta](../answers/README.es.md#recibir-el-aviso-de-un-fallo).

## Resumen

Di adónde escribir, qué prometes, qué está permitido y que la buena fe está protegida. Responde en orden: recibido, repetido, grave o no y cuándo, corregido. Juzga el fallo, y no el tono de quien escribe. Una respuesta clara hoy te trae el próximo aviso.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Eventos que merecen una alerta](../events-worth-an-alert/README.es.md) · [Siguiente: Responder a un incidente](../responding-to-an-incident/README.es.md)

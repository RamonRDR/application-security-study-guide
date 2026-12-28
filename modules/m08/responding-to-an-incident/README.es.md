# Responder a un incidente

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Contener un incidente, guardar las evidencias y escribir un informe sin culpables

## Prerrequisitos

[Recibir el aviso de un fallo](../receiving-a-report/README.es.md), y `app/alerts.py` de [Eventos que merecen una alerta](../events-worth-an-alert/README.es.md).

## Conceptos

Una alerta dice que alguien entró como Bruno. Tu primer impulso es arreglar: cambiar la contraseña, reiniciar el portal, borrar los archivos extraños. Cada una de estas acciones también destruye lo que te diría cómo entraron. En un incidente, el orden de las acciones importa más que la velocidad de cada una:

1. **Define quién coordina.** Una persona decide y anota las horas, y no repara.
2. **Guarda las evidencias.** Copia el log y la base de datos antes de cambiarlos y guarda el hash de cada copia. Toma un minuto.
3. **Contén.** Elige la acción más pequeña que detiene el daño ahora. Si el daño continúa mientras copias, contén primero y anota que lo hiciste.
4. **Averigua qué se alcanzó.** Separa lo que está demostrado, lo que es probable y lo que el log no puede decir.
5. **Avisa a quien tiene que saber.** Con datos personales puede haber un plazo legal. En el [GDPR](https://gdpr-info.eu/art-33-gdpr/), son 72 horas después de tener conocimiento. El área legal decide, desde el primer día.
6. **Vuelve y aprende.** Cierra la causa y escribe un informe sin culpables.

Sin culpables no es solo amabilidad. Si el informe dice "Bruno eligió una contraseña débil", la próxima persona esconde un error. Si dice "el portal aceptó una contraseña que se podía adivinar, y nadie leyó la alerta hasta las 9:20", hay dos cosas que corregir.

## Ejemplos

Copia el plan de la etapa a tu proyecto y léelo ahora, en un día tranquilo. Copia también la carpeta de un incidente inventado:

```bash
cp -r ../application-security-study-guide/stockgate/1.0/docs docs
cp -r ../application-security-study-guide/practice/m08/responding-to-an-incident incident
```

La historia: el 11 de junio de 2026, a las 8:40, Bruno llama a Carla, porque el portal rechaza la contraseña. A las 9:20 abres los logs de los dos últimos días, en el formato de `app/events.py`. Las horas están en UTC, y las personas y las direcciones son inventadas. Primero los hashes, después las alertas y después una dirección a lo largo del día:

```bash
python -c "import hashlib, sys; [print(hashlib.sha256(open(n, 'rb').read()).hexdigest(), n) for n in sys.argv[1:]]" incident/events/2026-06-10.jsonl incident/events/2026-06-11.jsonl
python -m app.alerts incident/events/2026-06-10.jsonl
python -m app.alerts incident/events/2026-06-11.jsonl
python incident/follow.py from 203.0.113.50 incident/events/2026-06-11.jsonl
```

## Resultados esperados

El 10 de junio no tiene alertas. El 11 tiene cuatro:

```text
ALERT: 203.0.113.50 tries the logins of 7 people. Check if any login of this address was accepted
ALERT: bruno entered after 4 refused logins. Ask bruno by another channel, and end the sessions
ALERT: elena entered after 4 refused logins. Ask elena by another channel, and end the sessions
ALERT: bruno asks for orders that are not theirs. Look at what this session did today
4 alert(s)
```

La dirección tiene 21 eventos. Estos son algunos de ellos:

```text
2026-06-11T02:11:04  login_refused     ana  203.0.113.50  address=POST /login  status=401
2026-06-11T02:16:39  login_refused     bruno  203.0.113.50  address=POST /login  status=401
2026-06-11T02:17:12  login_accepted    bruno  203.0.113.50
2026-06-11T02:18:30  request_refused   bruno  203.0.113.50  address=GET /orders/{order_id}  status=404  order=31
2026-06-11T02:19:31  request_refused   bruno  203.0.113.50  address=GET /orders/{order_id}  status=404  order=38
2026-06-11T02:20:15  request_refused   bruno  203.0.113.50  address=GET /staff/people  status=403
2026-06-11T02:24:40  second_factor_on  bruno  203.0.113.50
```

Ya tienes la primera hora, la última y una dirección en la que mirar. `follow.py` acepta cualquier campo: usa `who bruno` o `who elena` de la misma manera.

## Errores comunes

Terminar las sesiones y creer que se acabó, cuando el atacante sabe la contraseña. Escribir "no se accedió a nada más", cuando la verdad es "el log no lo muestra". Seguir solo las alertas, y no las horas alrededor. Llamar al número del perfil de una cuenta que el atacante controla: usa un número que tenías antes. Mezclar horas de dos zonas en una lista. Discutir de quién es la culpa mientras la sesión sigue abierta.

## Seguridad

No ataques de vuelta y no escanees la dirección del atacante: puede ser de otra víctima, y no tienes permiso. Trabaja sobre copias. Tienen datos personales, así que entrégalas a pocas personas y bórralas cuando termine el caso. En un incidente real, pide ayuda pronto.

## Actividad guiada

1. Escribe la lista de horas, desde el primer evento extraño hasta las 9:20. Después decide cuáles de las cuatro alertas pertenecen al incidente y cuál es una falsa alarma. ¿Cuál es tu evidencia?
2. Son las 9:25. Elige la contención y su orden. ¿Qué queda abierto si solo terminas las sesiones de Bruno? Mira el último evento de la dirección.
3. Dos hechos nuevos. El pedido 23 es de Vale Verde, y Carla lo aprobó a las 9:14 por 5100. La copia de seguridad de las 23:00 del día anterior dice 4100, y Bruno no cambió el precio. Lee qué funciones de tu `app/orders.py` y de tu `app/people.py` llaman a `record`. Después escribe tres listas: demostrado, probable y lo que el log no puede decir.
4. Escribe el informe en una página: resumen, horas, causa, qué ayudó, qué retrasó y acciones con responsable y fecha. Léelo como si fueras Bruno.
5. Comprueba tu portal una última vez, con todos los fallos de la guía, y compáralo con la etapa 1.0:

```bash
python ../application-security-study-guide/practice/check.py M02 M03 M04 M05 M06 M07 M08
```

Compara con la [respuesta](../answers/README.es.md#responder-a-un-incidente).

## Resumen

Coordinar, guardar, contener, averiguar, avisar, volver. Anota cada hora y separa lo que sabes de lo que supones. El informe nombra sistemas y decisiones, nunca un culpable. Con esto termina el módulo, y el portal no tiene ningún fallo plantado abierto. Eso no es lo mismo que un portal seguro: es un portal en el que muchos ataques dejan rastro, y en el que alguien sabe qué hacer.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Recibir el aviso de un fallo](../receiving-a-report/README.es.md)

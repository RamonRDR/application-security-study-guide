# Incidente, de la alerta al informe

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Reconstruir un ataque a partir de los logs, contenerlo, corregir el fallo y escribir el informe.

**Nivel:** Senior · **Tiempo:** 8-10 horas · **Antes:** [Responder a un incidente](../../modules/m08/responding-to-an-incident/README.es.md)

## Contexto

Un club de cafés da puntos a sus miembros, que pueden enviárselos entre ellos. Las personas de un hogar comparten un login y eligen un perfil. Las cajas de los cafés usan claves. A las 07:55 del 15 de septiembre de 2026 llega una alerta: un miembro que se unió ayer recibió 1570 puntos de 4 miembros.

Estás de guardia y la abres a las 08:05. Alguien ya copió las evidencias: el log de seguridad de los dos últimos días, la base de datos como estaba en ese momento y el texto de la alerta. Las personas y las direcciones son inventadas, y las horas están en UTC.

Una alerta es un comienzo, y no una conclusión. Puede contar a una persona honesta y olvidar a una que fue alcanzada. Vas a reconstruir lo que pasó, detenerlo, cerrar el fallo que lo permitió y explicarlo a las personas que confiaron en el club.

## Requisitos

1. Completa `timeline.json`. `account` es la cuenta que atacó, y `addresses` son las direcciones que usó. `first_switch` es la hora de la primera vez que entró en un perfil de otro hogar, y `last_action` es la hora del último evento del ataque. Copia las horas como están en el log.
2. En el mismo archivo, `reached` son los nombres de los miembros en cuyo perfil se entró, `points` es cuántos puntos perdió cada uno en el ataque, sin quien no perdió ninguno, y `keys` son los números de las claves que el ataque creó.
3. Completa `contain` en `app/contain.py`. Para cada nombre, termina las sesiones abiertas que abrió ese miembro, las sesiones abiertas que están usando el perfil de ese miembro y las claves de ese miembro. No se molesta a nadie más.
4. No borra ninguna fila: escribe la hora en `ended` y no toca una que ya había terminado. Escribe un evento `contained` para cada miembro, con el nombre en `member`. Con un nombre desconocido, lanza `LookupError` con un texto que tiene el nombre, y no cambia nada.
5. Cierra el fallo en `app/main.py`. Una cuenta entra solo en su propio perfil y en los de su hogar. Para cualquier otro, la respuesta es la de un perfil que no existe, 404 y `No such profile`, y se escribe el evento `switch_refused`, con el número en `asked`.
6. Escribe `report.md`, en cualquier idioma, a partir de la plantilla. Cada hora tiene una fuente, y lo que el log no puede decir tiene su propia lista.

## Inicio

Ejecuta los dos comandos en la carpeta de la guía, con el entorno de tu Stockgate activo. El primero crea el proyecto al lado de la guía. El segundo lo comprueba tantas veces como quieras, y nunca lo cambia:

```bash
python practice/exercise.py start m09/incident-from-alert-to-report ../incident-from-alert-to-report
python practice/exercise.py check m09/incident-from-alert-to-report ../incident-from-alert-to-report
```

La carpeta `evidence` tiene `alert.txt`, `events.jsonl` y `club.sql`. Solo léela. En cada evento, `account` es quien inició sesión y `member` es el perfil en uso. Un evento con `key` vino de una clave y no tiene cuenta. Sigue un valor con unas líneas de Python:

```python
import json
for line in open("evidence/events.jsonl", encoding="utf-8"):
    if "192.0.2.21" in json.loads(line).values():
        print(line, end="")
```

`python -m app` inicia el servicio en `http://127.0.0.1:8010` con una copia de la base de datos en `data`, y `python -m app.contain data NAME` trabaja en esa copia. Ejecuta el servicio una vez antes de la primera contención, y borra `data` para volver a las 08:05. El login es de otro servicio. Solo en esta copia, el texto de una sesión es `practice-s01` a `practice-s09`, en el orden de la tabla, y el texto de una clave es `practice-k1` a `practice-k4`.

## Qué ve el verificador

El verificador compara `timeline.json` con los hechos, aplica la contención a algunos miembros en una copia de los datos y prueba todas las sesiones y claves después. También intenta entrar en perfiles de otras personas y cambia de perfil dentro de un hogar.

No sabe qué nombres contendrías en la vida real, ni en qué orden. Busca un `TODO` olvidado en `report.md` y no lee nada más allí. Pide a un colega que lea el informe sin tu ayuda, y después compara con la [solución](solution/README.es.md).

## Rúbrica

| Criterio | Falta trabajo | Bien | Muy bien |
|---|---|---|---|
| Reconstrucción | Sigue solo la alerta o una dirección | Sigue la cuenta, las direcciones y la clave | Explica por qué cada evento honesto no es parte |
| Certeza | Las suposiciones aparecen como hechos | Lo demostrado, lo probable y lo desconocido están separados | Dice qué registro nuevo respondería lo desconocido |
| Contención | Algo queda abierto, o salen todos | Los alcanzados y el atacante, con las evidencias guardadas | Dice qué costó a personas honestas y quién les avisó |
| Causa y acciones | Una persona es culpable, o "tener cuidado" | Una causa en el sistema, y acciones con responsable y fecha | Cada acción habría evitado o acortado este incidente |

## Extensiones

1. Escribe la regla de una alerta que habría avisado en la primera visita, y pruébala con los dos días del log. ¿A quién molesta?
2. ¿Cómo devuelves los puntos, si `mauro` ya gastó una parte?

---

[Guía](../../docs/localized/README.es.md) · [Solución](solution/README.es.md) · [Anterior: Revisión de un servicio heredado](../inherited-service-review/README.es.md)

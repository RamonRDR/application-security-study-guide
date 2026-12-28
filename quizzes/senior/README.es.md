# Quiz Senior

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Escribe tus respuestas antes de abrir la página de respuestas. Compáralas de forma exacta: una letra, verdadero o falso, o el texto.

## Pregunta 1

Tienes un permiso por escrito para probar la tienda de un cliente. En un script de la tienda encuentras una clave del panel de control de una empresa de envíos, que el permiso no nombra. ¿Qué haces?

- **A.** Entrar una vez para confirmar que la clave funciona, y salir sin tocar nada
- **B.** Escribirlo en el informe final, en dos semanas, junto con los demás hallazgos
- **C.** Enviar tú la clave a la empresa de envíos, porque el panel es de ellos
- **D.** No usar la clave, anotar dónde está y llamar al contacto del permiso

## Pregunta 2

Un banco quiere una función para su equipo de soporte: "ver la aplicación como la ve el cliente", con un clic y sin la contraseña del cliente. ¿Qué amenaza es nueva y existe solo por esta función?

- **A.** Una persona desconocida adivina la contraseña de un cliente y lee el saldo
- **B.** Un empleado ordena una transferencia, y el registro dice que fue el cliente
- **C.** Un mensaje falso en nombre del banco le pide la contraseña a un cliente
- **D.** Una copia vieja de la base de datos queda en un lugar que más gente puede leer

## Pregunta 3

Una directora firmó la aceptación de un riesgo hasta diciembre: una herramienta interna de búsqueda es lenta y fácil de detener, y solo diez empleados llegan a ella. En marzo, la misma herramienta se abre a todos los clientes. Verdadero o falso: la aceptación sigue valiendo hasta diciembre.

- Verdadero
- Falso

## Pregunta 4

Un foro reserva el nombre `admin`. En la segunda llamada, la primera letra es una "a" ancha, otro carácter de Unicode que se ve casi igual. Escribe exactamente la línea que imprime este programa.

```python
import unicodedata

RESERVED = {"admin"}


def register(name):
    if name.casefold() in RESERVED:
        return "refused"
    return unicodedata.normalize("NFKC", name).casefold()   # the name that is saved


print(register("Admin"), register("\uff41dmin"))
```

## Pregunta 5

Doce servicios comprueban por sí mismos un token firmado, válido por 8 horas. Una persona fue despedida a las 9:00 y todavía abrió documentos a las 15:00. Los servicios no deben preguntar al servidor de login en cada petición. ¿Qué cambio ayuda más?

- **A.** Una clave de firma más larga, para que la persona despedida no cree otro token
- **B.** Un campo con el último día de trabajo, para que cada servicio compare la fecha
- **C.** Tokens de pocos minutos, y una consulta a la cuenta antes de cada nuevo
- **D.** Una orden al navegador, en el despido, para borrar el token que guarda

## Pregunta 6

En un sistema de proyectos, solo los editores de un proyecto cambian sus tareas. La función de abajo mueve una tarea a otro proyecto. ¿Qué comprobación falta?

```python
def move_task(person, task, body):
    if person not in task.project.editors:
        raise Refused("You may not change this task")
    task.project = find_project(body["project"])
    task.title = body.get("title", task.title)
```

- **A.** Que la persona también es editora del proyecto que recibe la tarea
- **B.** Que la persona es autora de la tarea, y no solo editora
- **C.** Que el proyecto del cuerpo tiene un número que nadie puede adivinar
- **D.** Que el título de la tarea llega sin ningún carácter de HTML

## Pregunta 7

Un servicio tiene una tabla con sus reglas. El framework acepta una dirección con o sin la barra final. Un visitante con el rol `guest` prueba tres direcciones. Escribe exactamente la línea que imprime este programa.

```python
RULES = {"/reports": {"manager"}, "/help": {"guest", "manager"}}


def allowed(role, path):
    rule = RULES.get(path)
    return not rule or role in rule


print(*[path for path in ("/reports", "/reports/", "/salaries") if allowed("guest", path)])
```

## Pregunta 8

Un sitio de noticias permite su propio script con un nonce en la política. Para responder más rápido, el equipo ahora guarda la cabecera y la parte superior de la página en una caché por una hora. Los comentarios de abajo se siguen escribiendo en cada visita, y un día se olvida un escape ahí. ¿Qué cambió con la caché?

- **A.** Nada, porque el nonce sigue siendo aleatorio y tan largo como antes
- **B.** Un comentario ahora puede traer el nonce correcto, y su script corre para los demás
- **C.** El script del sitio se detiene, porque un navegador acepta cada nonce solo una vez
- **D.** Nada, porque un script dentro de un comentario se rechaza con o sin nonce

## Pregunta 9

Una empresa activó el cifrado del disco de su servidor de base de datos. La máquina abre el disco sola cuando inicia. ¿Cuál de estos casos detiene esa protección?

- **A.** Un visitante cambia una consulta del sitio y lee la tabla de clientes
- **B.** Un empleado con login en la base de datos copia la tabla de clientes
- **C.** Alguien encuentra la copia diaria que la aplicación envía a una carpeta abierta
- **D.** Alguien se lleva a casa un disco viejo del servidor que fue a la basura

## Pregunta 10

Un servicio paga solo los montos pequeños, y una persona aprueba los grandes. Python también lee `NaN`, "no es un número", en un texto JSON. Escribe exactamente la línea que imprime este programa.

```python
import json


def decide(body):
    amount = json.loads(body)["amount"]
    if amount > 500:
        return "wait"
    return "pay"


print(decide('{"amount": 900}'), decide('{"amount": NaN}'))
```

## Pregunta 11

Un servicio acepta imágenes de hasta 5 MB y crea una versión más pequeña. Llega un PNG de 200 KB, con 30000 por 30000 píxeles de un solo color. El proceso usa toda la memoria y cae. ¿Qué reparación va a la causa?

- **A.** Bajar el límite del archivo de 5 MB a 1 MB, y rechazar con 413
- **B.** Comprobar los primeros bytes del archivo, y aceptar solo una imagen de verdad
- **C.** Leer el ancho y el alto, y rechazar antes de abrir los píxeles
- **D.** Reiniciar el proceso apenas caiga, para que los demás esperen poco

## Pregunta 12

Hoy cerraste una puerta que estuvo abierta 75 días. El servicio guarda sus logs por 30 días, y no muestran ningún acceso extraño. Un cliente pregunta: "¿alguien leyó mis datos?" ¿Qué respuesta es honesta y útil?

- **A.** En los últimos 30 días no vimos ningún acceso. De los 45 días anteriores no tenemos log y no podemos decirlo
- **B.** No. Leímos cada línea de nuestros logs, y muestran que nadie abrió los datos de ningún cliente
- **C.** Sí. La puerta estuvo abierta 75 días, así que consideramos que se leyeron todos los datos de todos
- **D.** Todavía estamos analizando el caso, y te escribiremos solo cuando tengamos una respuesta final

---

[Guía](../../docs/localized/README.es.md) · [Respuestas](../../quizzes/senior/answers/README.es.md)

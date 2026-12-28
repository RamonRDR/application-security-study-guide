# Quiz Mid-level

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Escribe tus respuestas antes de abrir la página de respuestas. Compáralas de forma exacta: una letra, verdadero o falso, o el texto.

## Pregunta 1

Cualquier cliente de una tienda podía abrir la factura de otro. Después de la reparación, la prueba del ataque pasa: la factura de otra persona responde 404. Al día siguiente, nadie puede abrir ninguna factura. ¿Qué prueba faltaba?

- **A.** El mismo ataque de muchos otros clientes, contra muchas otras facturas
- **B.** El dueño abre una factura, recibe 200 y encuentra en ella el total correcto
- **C.** Un cliente pide una factura que no existe y recibe el mismo 404
- **D.** Un visitante sin sesión pide una factura y es enviado al login

## Pregunta 2

Un repartidor marca un paquete como entregado en una aplicación. El cliente dice que no llegó nada, y el repartidor dice que nunca pulsó el botón. La tabla guarda solo `delivered = 1`. ¿Qué cambio responde a esta amenaza?

- **A.** Cifrar la columna, para que nadie de fuera de la empresa pueda leerla
- **B.** Pedir a los repartidores un segundo factor al inicio de cada día de trabajo
- **C.** Esconder el botón cuando el paquete no está en la ruta del repartidor
- **D.** Guardar quién lo marcó, cuándo y desde dónde, en un registro que no puedan editar

## Pregunta 3

Un formulario acepta el nombre de un informe, y esta expresión lo comprueba antes de que el nombre entre en una cabecera y en un log. ¿Cuáles de los tres nombres acepta?

```python
import re

RULE = re.compile(r"^[a-z]{3,20}$")
for name in ("sales", "sales\n", "sales today"):
    print(RULE.match(name) is not None)
```

- **A.** El primero y el segundo, porque `$` permite un salto de línea al final
- **B.** Solo el primero, porque un salto de línea no es una de las letras de la lista
- **C.** El primero y el tercero, porque `match` mira solo el comienzo del texto
- **D.** Los tres, porque cada uno tiene al menos tres letras seguidas

## Pregunta 4

Una liga de fútbol guarda los nombres de los equipos desde un formulario, y un programa imprime un informe cada noche. Las dos partes están abajo. ¿Dónde está el problema?

```python
# The form, during the day
db.execute("INSERT INTO teams (name) VALUES (?)", (name,))

# The report, at night
for (name,) in db.execute("SELECT name FROM teams").fetchall():
    goals = db.execute(f"SELECT SUM(goals) FROM matches WHERE team = '{name}'").fetchone()[0]
    print(name, goals)
```

- **A.** En ningún lugar: el parámetro del formulario ya hizo seguro el nombre
- **B.** En el formulario: guarda un nombre sin rechazar antes las comillas
- **C.** En el informe: el nombre guardado sigue siendo un texto que eligió un visitante
- **D.** En ningún lugar: el informe corre de noche, y ningún visitante lo alcanza

## Pregunta 5

En un sitio, una persona con la sesión abierta cambia el correo de la cuenta en un solo paso. Los códigos de contraseña olvidada van a ese correo. Alguien encuentra una sesión abierta en una computadora compartida. ¿Qué cambio limita más el daño?

- **A.** Mostrar el correo nuevo en el perfil, para que el dueño note el cambio
- **B.** Enviar un código al correo nuevo, y guardarlo solo después de escribir el código
- **C.** Pedir la contraseña otra vez, y enviar un aviso al correo anterior
- **D.** Aceptar solo un correo con un dominio válido que ninguna otra cuenta usa

## Pregunta 6

Varios equipos comparten una tabla de notas, y una búsqueda debe mostrar solo las notas del equipo. Alguien agregó una condición para las notas archivadas. Escribe exactamente la línea que imprime este programa.

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE notes (team TEXT, title TEXT, archived INTEGER)")
db.executemany("INSERT INTO notes VALUES (?, ?, ?)", [
    ("red", "plan A", 0), ("red", "party", 0), ("blue", "plan B", 0), ("blue", "salaries", 1)])

query = "SELECT title FROM notes WHERE team = ? AND title LIKE ? OR archived = 1 ORDER BY title"
print(", ".join(row[0] for row in db.execute(query, ("red", "%plan%"))))
```

## Pregunta 7

Una página está abierta en `https://shop.example/cart`. ¿Cuántas de estas cinco direcciones tienen el mismo origen que la página? Escribe solo el número.

```text
https://shop.example/help?page=2
https://shop.example:443/cart
https://SHOP.example/cart
http://shop.example/cart
https://pay.shop.example/cart
```

## Pregunta 8

Un servicio envía enlaces de descarga con un HMAC, y cada enlace funciona por 7 días. El equipo quiere cambiar la clave, como hace cada año, sin romper los enlaces ya enviados. Nadie de fuera conoce la clave anterior. ¿Qué plan es correcto?

- **A.** La clave anterior firma 7 días más, y el último día la nueva toma su lugar
- **B.** La clave nueva firma desde hoy, y la anterior solo comprueba enlaces 7 días más
- **C.** Las dos claves firman por turnos 7 días, y después el servicio olvida la anterior
- **D.** La clave nueva firma y comprueba desde hoy, y las personas piden sus enlaces otra vez

## Pregunta 9

Una tienda guarda el SHA-256 de cada número de tarjeta de 16 dígitos. En otras columnas guarda los seis primeros y los cuatro últimos dígitos, para mostrarlos a los empleados. Verdadero o falso: quien copia esa tabla no puede encontrar los números completos, porque nadie puede deshacer un hash.

- Verdadero
- Falso

## Pregunta 10

Un servicio abre solo imágenes de `photos.example`. Antes de abrir la dirección, hace la comprobación de abajo. Escribe exactamente la línea que imprime el programa.

```python
from urllib.parse import urlsplit

address = "https://photos.example@127.0.0.1/private.png"
if address.startswith("https://photos.example"):
    print(urlsplit(address).hostname)
```

## Pregunta 11

Un sistema escolar crea el informe anual de un curso en 90 segundos, dentro de la petición. Tiene 10 procesos de trabajo, y cada persona puede hacer 60 peticiones por minuto. Una mañana, un docente pulsa el botón muchas veces y todo el sitio se detiene. ¿Qué cambio va a la causa?

- **A.** Duplicar el número de procesos, para que un informe nunca ocupe el último
- **B.** Bajar el límite a 20 peticiones por minuto para cada persona de la escuela
- **C.** Aumentar el tiempo que espera el navegador, para que nadie lo pulse otra vez
- **D.** Correr como máximo dos informes a la vez, fuera de la petición, y uno por persona

## Pregunta 12

Una auditoría encuentra un fallo en la biblioteca que convierte imágenes subidas en miniaturas: una imagen preparada ejecuta código. Cualquier persona con cuenta sube imágenes. La corrección existe solo en una nueva versión mayor, y el cambio necesita dos semanas. ¿Qué haces?

- **A.** Apagar las miniaturas hoy, y preparar la actualización con fecha y responsable
- **B.** Dejarlo como está dos semanas, porque un atacante necesitaría una cuenta
- **C.** Instalar la nueva versión hoy, y reparar lo que se rompa cuando se quejen
- **D.** Marcar el hallazgo como aceptado, porque no hay corrección para la versión en uso

---

[Guía](../../docs/localized/README.es.md) · [Respuestas](../../quizzes/mid/answers/README.es.md)

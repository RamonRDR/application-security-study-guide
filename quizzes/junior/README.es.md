# Quiz Junior

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Escribe tus respuestas antes de abrir la página de respuestas. Compáralas de forma exacta: una letra, verdadero o falso, o el texto.

## Pregunta 1

Una clínica envía a cada paciente un enlace al resultado de un examen. ¿Qué frase describe un fallo, algo que el equipo puede quitar del sistema?

- **A.** Un vecino de un paciente quiere saber el resultado del examen
- **B.** Un resultado que se filtra puede costarle a un paciente un empleo o una amistad
- **C.** La página del enlace muestra el resultado sin preguntar quién la abrió
- **D.** Probablemente alguien probará los enlaces de otros pacientes este año

## Pregunta 2

La regla dice que una persona desconocida no puede leer un informe. Nadie escribió la protección todavía, y esta prueba ya pasa. ¿Qué demuestra?

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI()


@app.get("/reports/{number}")
def read_report(number: int):
    return {"number": number, "total": 900}


def test_a_stranger_does_not_read_a_report():
    answer = TestClient(app).get("/report/7")
    assert answer.status_code != 200
```

- **A.** Nada sobre la regla, porque ninguna función responde en la dirección que pide
- **B.** Que el framework rechaza a los visitantes sin login hasta que alguien los permite
- **C.** Que la regla ya se cumple, porque toda respuesta distinta de 200 es un rechazo
- **D.** Que el informe 7 no existe, así que la prueba necesita el número de un informe real

## Pregunta 3

Un gimnasio tiene una aplicación para reservar clases. ¿Qué frase es un requisito de seguridad que una prueba puede demostrar que es falso?

- **A.** La función que cancela una reserva llama a `check_owner` antes de cambiar los datos
- **B.** Las reservas de los socios están protegidas contra cualquier acceso no autorizado
- **C.** La página de las reservas sigue las mejores prácticas de control de acceso del mercado
- **D.** Un socio que cancela la reserva de otra persona recibe 404, y la reserva sigue ahí

## Pregunta 4

Un municipio muestra sus eventos públicos. El visitante escribe el nombre de la ciudad, y aquí alguien escribió uno extraño. Escribe exactamente la línea que imprime este programa.

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE events (name TEXT, city TEXT, public INTEGER)")
db.executemany("INSERT INTO events VALUES (?, ?, ?)", [
    ("Book fair", "Lima", 1), ("Concert", "Lima", 1),
    ("Budget meeting", "Lima", 0), ("Audit", "Quito", 0)])

city = "Nowhere' OR 'a' = 'a"
count = "SELECT COUNT(*) FROM events WHERE public = 1 AND city = "
joined = db.execute(count + f"'{city}'").fetchone()[0]
apart = db.execute(count + "?", (city,)).fetchone()[0]
print(joined, apart)
```

## Pregunta 5

Un servicio de fotos ejecuta otro programa con `subprocess.run(["resize", name])`, sin shell. El visitante elige `name`, y `resize` lee sus argumentos con el código de abajo. ¿Qué pasa cuando `name` es `--delete-originals`?

```python
parser = argparse.ArgumentParser(prog="resize")
parser.add_argument("photos", nargs="*")
parser.add_argument("--delete-originals", action="store_true")
options = parser.parse_args()
```

- **A.** El programa busca una foto con ese nombre, porque una lista lo mantiene como dato
- **B.** El programa activa la opción, porque es él quien decide qué significa cada argumento
- **C.** Python rechaza la llamada, porque un texto que empieza con guion necesita comillas
- **D.** El sistema inicia un segundo comando, porque los guiones terminan el nombre del primero

## Pregunta 6

Un sitio escribe el rol de la persona en una cookie, en base64, "para que nadie pueda leerla ni cambiarla". Escribe exactamente la línea que imprime este programa.

```python
import base64

cookie = base64.b64encode(b"user=mia&role=guest")

# Mia changes the cookie in the browser and sends it back.
changed = base64.b64encode(base64.b64decode(cookie).replace(b"guest", b"admin"))

# The server reads the cookie that arrived.
print(base64.b64decode(changed).decode().split("role=")[1])
```

## Pregunta 7

La tienda en `https://shop.example` responde a un login con esta cabecera. La empresa también tiene `https://blog.shop.example`, un sistema antiguo que mantiene otro equipo. ¿Quién recibe la cookie?

```http
Set-Cookie: session=EXAMPLE; Domain=shop.example; Path=/; Secure; HttpOnly
```

- **A.** Solo la tienda, porque `Domain` limita la cookie exactamente a este host
- **B.** Solo la tienda, porque `HttpOnly` mantiene la cookie lejos de otros sistemas
- **C.** La tienda, y el blog solo cuando un enlace de la tienda lleva hasta él
- **D.** La tienda y el blog, porque `Domain` también cubre los subdominios

## Pregunta 8

En una biblioteca, cada lector termina solo sus propios préstamos. La función de abajo termina un préstamo, y `person` viene de la sesión. ¿Qué petición muestra la comprobación que falta?

```python
@app.post("/loans/{number}/end")
def end_loan(number: int, person: LoggedIn):
    if person.role != "member":
        raise HTTPException(403)
    loan = find_loan(number)
    if loan is None:
        raise HTTPException(404)
    loan.ended = True
```

- **A.** Un lector envía el número de un préstamo de otro lector
- **B.** Un visitante sin sesión envía el número de cualquier préstamo
- **C.** Un bibliotecario envía el número de un préstamo de un lector
- **D.** Un lector envía el número de un préstamo que no existe

## Pregunta 9

La API de una aplicación de transporte responde con el registro completo del conductor, y la aplicación en el teléfono muestra solo el nombre y el auto. Verdadero o falso: un pasajero no puede leer la dirección de la casa del conductor, porque ninguna pantalla la muestra.

- Verdadero
- Falso

## Pregunta 10

Un restaurante escapa el nombre de un plato cuando llega el formulario, y la página lo escapa otra vez. Escribe exactamente la línea que imprime este programa.

```python
from html import escape

saved = escape("Fish & chips")       # when the form arrives
print(f"<h1>{escape(saved)}</h1>")   # when the page is written
```

## Pregunta 11

Un servicio entrega archivos de una carpeta pública. Para mantener a los visitantes dentro de ella, un colega quita `../` del nombre. ¿Qué imprime este programa?

```python
name = "....//....//config.yaml"
print(name.replace("../", ""))
```

- **A.** `config.yaml`
- **B.** `../../config.yaml`
- **C.** `....//....//config.yaml`
- **D.** `..//..//config.yaml`

## Pregunta 12

Un colega quiere agregar un paquete pequeño que una persona desconocida publicó la semana pasada. La herramienta de auditoría responde "no known vulnerabilities found". ¿Qué dice esa respuesta?

- **A.** Que la herramienta leyó el código del paquete y no encontró ninguna línea peligrosa
- **B.** Que el archivo es el mismo que publicó el autor, sin ningún cambio
- **C.** Que nadie registró un fallo de esta versión en la lista que lee la herramienta
- **D.** Que el índice público comprobó al autor antes de aceptar el paquete

---

[Guía](../../docs/localized/README.es.md) · [Respuestas](../../quizzes/junior/answers/README.es.md)

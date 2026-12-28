# M02: Respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Datos que se convierten en código

1. Las tres son inyecciones:

| Lugar | Del código | Del visitante | Intérprete |
|---|---|---|---|
| La consulta en `orders` | Todo lo demás | `search`, entre las comillas | SQLite |
| El saludo en `profile` | Nada | El texto entero, guardado antes | Jinja2 |
| El comentario en `order.html` | La página alrededor | `comment.text`, guardado antes | El navegador |

Este módulo corrige las dos primeras. La tercera depende de cómo funcionan los navegadores, y M05 la corrige. El saludo es el caso extremo: el visitante escribe la plantilla entera.

2. No. `rule` tiene uno de dos textos, y ambos están escritos en la función. El papel de la persona solo elige entre ellos.
3. Un artículo con `;`, como `Boxes; large`, crea una columna más, y un salto de línea crea una fila más. Usa el módulo `csv` de Python, que pone comillas alrededor de esos valores. Una buena respuesta nombra el carácter, el intérprete (el programa que lee las columnas) y un formato que marca los límites.

[Volver a la lección](../data-that-becomes-code/README.es.md)

## Validar en la frontera

1. En `app/partners.py`:

```python
from pydantic import BaseModel, Field

from app.orders import OrderId, find_order
```

```python
class Delivery(BaseModel):
    order: int = Field(ge=1, le=2**63 - 1)
    status: Literal["sent", "delivered"]
```

En `tracking`, cambia `order_id: int` por `order_id: OrderId`. La prueba:

```python
def test_the_notice_of_the_carrier_has_a_possible_number(visitor):
    assert visitor.post("/webhooks/deliveries", json={"order": 10**30, "status": "sent"}).status_code == 422
```

2. La guía usa 200 para el saludo, que es una frase, y 1000 para un comentario, que es un párrafo. Otros números sirven si el motivo viene del uso. En `app/people.py`, debajo de `PHONE` y después de la comprobación del teléfono:

```python
LONGEST_GREETING = 200
```

```python
    if len(str(form.get("greeting", ""))) > LONGEST_GREETING:
        raise HTTPException(422, "The greeting is too long")
```

En `app/orders.py`, la función `comment` recibe `text: Annotated[str, Form(max_length=1000)]`. La prueba:

```python
def test_long_texts_are_refused(log_in):
    ana = log_in("ana")
    assert ana.post("/profile", data={"greeting": "a" * 201}).status_code == 422
    assert ana.post("/orders/1/comments", data={"text": "a" * 1001}).status_code == 422
```

3. Los tres. Las 43 pruebas pasan, las dos que esperan a M04 siguen como `xfailed`, y el verificador dice:

```text
problem: sql-in-the-search: the attack still works
problem: greeting-runs-as-a-template: the attack still works
problem: error-with-details: the attack still works
3 flaw(s) attacked, 13 normal use(s): 3 problem(s).
```

El texto `' OR 1 = 1 --` tiene 13 caracteres y es una búsqueda válida. En los errores, cerraste dos entradas de tres. La última lección encuentra la tercera y explica por qué no basta con cerrar entradas una por una.

[Volver a la lección](../validating-at-the-border/README.es.md)

## Inyección de SQL en el portal

1. Es seguro y no ordena. SQLite recibe el valor `'price'`, un texto igual para toda fila, así que la opción no tiene efecto. No aparece ningún error, y lo que lo muestra es una prueba.
2. Para Ana, la cinta (`Packing tape`) cuesta menos que las cajas (`Paper boxes`):

```python
def test_the_order_of_the_list_is_one_of_three(log_in):
    ana = log_in("ana")
    page = ana.get("/orders", params={"sort": "price"}).text
    assert page.index("Packing tape") < page.index("Paper boxes")
    assert ana.get("/orders", params={"sort": "price DESC"}).status_code == 422


def test_the_wildcards_are_common_characters(log_in):
    ana = log_in("ana")
    for search in ("%", "_", "\\"):
        assert "Paper boxes" not in ana.get("/orders", params={"search": search}).text
```

3. Importa `Literal` junto con `Annotated`. Debajo de `OrderId`:

```python
# The name of a column cannot be a parameter, so the visitor chooses a key and the code has the SQL.
SORTS = {"number": "id", "item": "item, id", "price": "price, id"}
```

La función completa:

```python
@router.get("/orders", response_class=HTMLResponse)
def orders(request: Request, db: Database, person: Person,
           search: Annotated[str, Query(max_length=100)] = "",
           sort: Literal["number", "item", "price"] = "number") -> Response:
    rule = "1 = 1" if person["role"] == "staff" else "company = :company"
    query = f"SELECT * FROM orders WHERE {rule} AND item LIKE :search ESCAPE '\\' ORDER BY {SORTS[sort]}"
    found = db.execute(query, {"company": person["company"], "search": f"%{as_text(search)}%"}).fetchall()
    return pages.TemplateResponse(request, "orders.html", {
        "person": person, "orders": found, "search": search, "sort": sort, "sorts": SORTS})
```

`Literal` responde 422 a cualquier otro texto, y `SORTS` garantiza que solo SQL de tu código entra en la consulta. En `app/templates/orders.html`, cambia el formulario:

```html
<form>
  <label>Item <input name="search" value="{{ search }}" maxlength="100"></label>
  <label>Order by <select name="sort">{% for name in sorts %}<option{% if name == sort %} selected{% endif %}>{{ name }}</option>{% endfor %}</select></label>
  <button>Search</button>
</form>
```

Las 46 pruebas pasan, y el verificador acepta `sql-in-the-search`.

[Volver a la lección](../sql-injection-in-the-portal/README.es.md)

## Ejecutar comandos del sistema

1. El visitante elige `name`, al enviar el documento. `folder` tiene solo el número del pedido, pero la función no lo sabe. El nombre `note.txt && echo this also ran` demuestra el shell. El nombre `--version` demuestra la opción: `tar` muestra su versión y no comprime nada.
2. `cwd` ocupa el lugar de `cd`, y `check=True` convierte un error del programa en una excepción:

```python
def pack(folder, name):
    subprocess.run(["tar", "-czf", "copy.tar.gz", "--", name], cwd=folder, check=True, timeout=30)
```

3. La biblioteca estándar ya lo hace:

```python
def pack(folder, name):
    with tarfile.open(folder / "copy.tar.gz", "w:gz") as copy:
        copy.add(folder / name, arcname=name)
```

Esta es la mejor aquí: nadie lee una línea de comandos. Ninguna versión comprueba si `name` sale de la carpeta, con `..`, por ejemplo. Ese es otro fallo, y M07 trata de él.

[Volver a la lección](../running-system-commands/README.es.md)

## Plantillas que vienen de usuarios

1. El script muestra:

```text
greeting: Hello, {{ company }}!
  in turns: Hello, 555-0101 Ltd!
  once:     Hello, {{ phone }} Ltd!
greeting: {{ 111 * 111 }} and {{ role }}
  in turns: {{ 111 * 111 }} and {{ role }}
  once:     {{ 111 * 111 }} and {{ role }}
```

2. Un valor se convirtió en comando. En la segunda vuelta, el nombre de la empresa se lee otra vez, y su `{{ phone }}` se obedece. Aquí el daño es pequeño, pero no lo sería con un secreto entre los valores. `fill_once` lee el texto del saludo una vez y nunca lee los valores. En ambas, un nombre fuera de la lista queda como texto.
3. Ventaja: está listo, lee el texto una vez y solo reemplaza nombres, sin atributos ni cuentas. Límite: `$` es común en textos con precios. `substitute` produce `ValueError` con `$5`, y `safe_substitute` lo deja como está. Las personas también tienen que aprender que `$$` significa un `$`. Otro buen límite: las personas ya conocen `{{ company }}`, y sus saludos guardados dejarían de funcionar.

[Volver a la lección](../templates-from-users/README.es.md)

## Deserialización insegura

1. Solo se acepta el tercero:

- Con `role`: rechazado por la línea de los campos. Un campo que nadie espera se rechaza, no se ignora en silencio.
- Con `7`: rechazado por la línea de `search`, porque no es un texto.
- Con `' OR 1 = 1 --`: aceptado, y es correcto. Es un texto válido. Lo que lo hace inofensivo es el parámetro de la consulta.
- La lista: rechazada por la línea de los campos, porque no es un `dict`.

2. Escribe un texto en el formato ISO, con `date.today().isoformat()`, y léelo con `date.fromisoformat(...)`, que produce `ValueError` para un texto que no es una fecha. Comprueba antes que el valor es un texto y agrega `"date"` a los campos esperados. Decide también si una fecha en el futuro tiene sentido.
3. Por ejemplo: primero, el servicio empieza a escribir solo JSON. Segundo, un script que se ejecuta una vez, en ese disco, lee cada archivo antiguo con pickle, lo escribe en JSON y lo pasa por la misma validación. Tercero, borra los archivos antiguos y el código que lee pickle.

Un buen plan termina sin ningún `pickle.loads` en el servicio, guarda una copia hasta comprobar la conversión y dice por qué se puede confiar en los archivos antiguos: solo el servicio los escribió.

[Volver a la lección](../unsafe-deserialization/README.es.md)

## Expresiones regulares lentas

1. A: sí, de muchísimas formas, porque una repetición está dentro de otra. B: no, una repetición lo lee todo. C: sí, pero de menos formas: solo se mueve el punto entre las dos partes.
2. Solo A es lenta con estos tamaños, y el script se detiene pronto. B y C se quedan en milésimas de milisegundo.
3. C también era lenta, y las entradas cortas lo ocultaban. En el mismo equipo:

```text
slow [0-9]+[0-9]+
  1000 digits:      2.555 ms
  2000 digits:     10.045 ms
  4000 digits:     40.110 ms
  8000 digits:    162.599 ms
```

El doble de tamaño cuesta unas cuatro veces más. Es un crecimiento menor que el de A, donde dos caracteres hacen eso. Con un límite de 100 caracteres, C no hace daño. Sin límite, un texto largo sí.

4. A es `[0-9]*`: dígitos, o nada. C es `[0-9]{2,}`: dos dígitos o más. Para asegurarte de que una expresión nueva acepta los mismos textos, compara las dos con muchos textos cortos. La prueba de esta lección, en `tests/test_practice_m02.py`, lo hace con todos los textos de hasta seis caracteres.

[Volver a la lección](../slow-regular-expressions/README.es.md)

## Errores que hablan de más

1. Un número enorme en la dirección de un pedido, un número enorme en el aviso del transportista y un documento con un nombre de 300 letras y `.txt`. Los límites de `OrderId` y `Delivery` cerraron los dos primeros.
2. La causa es el manejo que muestra los detalles, no el nombre. Con el nombre limitado, un disco lleno o una base de datos bloqueada mostraría la misma página. Limitar el nombre es bueno, y es otro trabajo: M07 vuelve a los archivos. Una buena respuesta da un error que ninguna validación puede evitar.
3. La primera parece tener dos errores, y el segundo de ellos nunca ocurrió:

```text
ERROR wrong password for ana
ERROR payment of order 3 refused
ERROR wrong password for 'ana\nERROR payment of order 3 refused'
```

En el portal, el framework ya quita los saltos de línea de `request.url.path`. El `%r` no depende de eso, y es un buen hábito para cualquier valor que eligió un visitante.

4. Las 48 pruebas pasan, si escribiste las de la guía, y el verificador acepta el módulo:

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py M02
```

```text
3 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

Para comparar en Bash:

```bash
diff -r -x __pycache__ app ../application-security-study-guide/stockgate/0.2/app
```

En PowerShell, compara un archivo cada vez. Este comando no se ejecutó para esta lección:

```powershell
Compare-Object (Get-Content app/main.py) (Get-Content ../application-security-study-guide/stockgate/0.2/app/main.py)
```

Encontrarás diferencias pequeñas: la versión, algunas anotaciones de tipos, el orden de unas pocas líneas y el `maxlength` de la página de perfil. En dos puntos tu copia va por delante: la página de los empleados y el precio después de la aprobación, que corregiste en M00 y que las etapas solo corrigen en 0.4. La etapa es una buena solución, no la única.

[Volver a la lección](../errors-that-say-too-much/README.es.md)

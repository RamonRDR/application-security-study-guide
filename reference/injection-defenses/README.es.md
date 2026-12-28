# Defensas contra inyección

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Cómo mantener el texto de un visitante como dato cuando lo lee SQL, un comando, una plantilla u otro intérprete.

## Parameterized Query

Envía el valor a la base de datos separado del SQL, así que el valor nunca forma parte del comando.

**Forma**

```python
db.execute("SELECT columns FROM table WHERE column = ?", (value,))
```

**Ejemplo**

```python
person = db.execute("SELECT * FROM people WHERE name = ?", (name,)).fetchone()
```

**Cuidado:** Un parámetro reemplaza solo un valor. No sirve para el nombre de una tabla o columna, ni para una dirección como `DESC`.

**Aprende:** [Inyección de SQL en el portal](../../modules/m02/sql-injection-in-the-portal/README.es.md) · [Documentación](https://docs.python.org/3/library/sqlite3.html)

## SQL Identifier Allowlist

Deja que el visitante elija una clave, mientras el SQL de cada opción queda en el código. Úsalo para las partes que no pueden ser parámetros.

**Forma**

```python
ALLOWED = {"key of the visitor": "SQL of the code"}
query = f"SELECT columns FROM table ORDER BY {ALLOWED[key]}"
```

**Ejemplo**

```python
# The name of a column cannot be a parameter, so the visitor chooses a key and the code has the SQL.
SORTS = {"number": "id", "item": "item, id", "price": "price, id"}
```

**Cuidado:** Rechaza una clave desconocida antes de la consulta, por ejemplo con `Literal` en la ruta. Nunca uses el texto del visitante cuando la clave no aparece.

**Aprende:** [Inyección de SQL en el portal](../../modules/m02/sql-injection-in-the-portal/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)

## LIKE Wildcard Escape

Hace de `%` y `_` caracteres comunes en una búsqueda, para que la gente encuentre el texto que escribió.

**Forma**

```sql
SELECT columns FROM table WHERE column LIKE :text ESCAPE '\'
```

**Ejemplo**

```python
def as_text(search: str) -> str:
    """In LIKE, % and _ are wildcards. The backslash turns them into common characters."""
    return re.sub(r"([\\%_])", r"\\\1", search)
```

**Cuidado:** El valor sigue yendo como parámetro. Esto corrige una búsqueda equivocada, no una inyección, y sin `ESCAPE` SQLite no le da ningún sentido especial a la barra invertida.

**Aprende:** [Inyección de SQL en el portal](../../modules/m02/sql-injection-in-the-portal/README.es.md) · [Documentación](https://www.sqlite.org/lang_expr.html)

## Input Validation

Dice en la frontera qué tipo, límites, opciones y longitud se aceptan, y rechaza el resto.

**Forma**

```python
Name = Annotated[type, Path(ge=smallest, le=largest)]
text: Annotated[str, Form(max_length=longest)]
choice: Literal["first", "second"]
```

**Ejemplo**

```python
# The largest whole number that SQLite keeps. Anything outside these limits is refused with 422.
OrderId = Annotated[int, Path(ge=1, le=2**63 - 1)]
```

**Cuidado:** Por sí sola no evita ninguna inyección. `O'Brien` es un nombre válido, y una consulta que une textos todavía se rompe con él.

**Aprende:** [Validar en la frontera](../../modules/m02/validating-at-the-border/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)

## subprocess.run Without a Shell

Llama a otro programa con una lista de argumentos, para que ningún shell lea el texto del visitante.

**Forma**

```python
subprocess.run([program, argument], capture_output=True, text=True, timeout=seconds)
```

**Ejemplo**

```python
subprocess.run([sys.executable, str(PROGRAM), "--", text], capture_output=True, text=True, timeout=10)
```

**Cuidado:** En Windows, un archivo `.bat` o `.cmd` puede iniciar un shell incluso con una lista. Prefiere una biblioteca cuando hace el mismo trabajo.

**Aprende:** [Ejecutar comandos del sistema](../../modules/m02/running-system-commands/README.es.md) · [Documentación](https://docs.python.org/3/library/subprocess.html)

## End of Options (--)

Le dice al programa llamado que todo lo que sigue es un valor, incluso un texto que empieza con guion.

**Forma**

```text
program --option -- value
```

**Ejemplo**

```text
python labels.py --every-company       the visitor turned on an option of the staff
python labels.py -- --every-company    the program looks for a label with this text
```

**Cuidado:** Es una convención, y algunos programas no la siguen. Prueba el tuyo, y rechaza los valores que empiezan con `-` cuando no la sigue.

**Aprende:** [Ejecutar comandos del sistema](../../modules/m02/running-system-commands/README.es.md) · [Documentación](https://pubs.opengroup.org/onlinepubs/9799919799/basedefs/V1_chap12.html)

## Text Replacement Instead of a Template

Le da a una persona un nombre para usar en un texto, sin darle un lenguaje de plantillas que se ejecuta en tu servidor.

**Forma**

```python
text.replace("{{ name }}", value)
```

**Ejemplo**

```python
def read_greeting(text: str, company: str) -> str:
    """The only thing that a greeting can do is to show the company."""
    return text.replace("{{ company }}", company)
```

**Cuidado:** Un sandbox reduce el daño de una plantilla escrita por un visitante, y no quita la causa. `str.format` tampoco es una salida: lee atributos.

**Aprende:** [Plantillas que vienen de usuarios](../../modules/m02/templates-from-users/README.es.md) · [Documentación](https://jinja.palletsprojects.com/en/stable/sandbox/)

## json.loads Instead of pickle.loads

Lee datos que vinieron de afuera en un formato que no puede pedir la llamada de una función.

**Forma**

```python
data = json.loads(content)
```

**Ejemplo**

```python
saved = json.loads(content)
if not isinstance(saved, dict) or set(saved) != {"search", "sort"}:
    raise ValueError("wrong fields")
```

**Cuidado:** JSON quita el código, y no los valores equivocados. Comprueba los campos, los tipos y el tamaño después de leer. Una comprobación después de `pickle.loads` llega tarde.

**Aprende:** [Deserialización insegura](../../modules/m02/unsafe-deserialization/README.es.md) · [Documentación](https://docs.python.org/3/library/pickle.html)

## ReDoS-Safe Regular Expression

Divide cada texto de una sola forma, para que una entrada que casi coincide no pueda ocupar el procesador.

**Forma**

```text
slow: a repetition inside another, where the separator is optional    ([0-9]+[ -]?)+
fast: one repetition, with a maximum                                  [0-9][0-9 -]{2,18}[0-9]
```

**Ejemplo**

```python
PHONE = re.compile(r"[0-9][0-9 -]{2,18}[0-9]")
valid = PHONE.fullmatch(phone) is not None
```

**Cuidado:** Limita la longitud antes de la expresión, y mide con un carácter equivocado al final. Las entradas buenas coinciden enseguida y esconden el problema.

**Aprende:** [Expresiones regulares lentas](../../modules/m02/slow-regular-expressions/README.es.md) · [Documentación](https://community.owasp.org/attacks/Regular_expression_Denial_of_Service_-_ReDoS)

---

[Guía](../../docs/localized/README.es.md) · [Referencia](../README.es.md) · [Anterior: Amenazas y riesgo](../threats-and-risk/README.es.md) · [Siguiente: Contraseñas e inicio de sesión](../passwords-and-login/README.es.md)

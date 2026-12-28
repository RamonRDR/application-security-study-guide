# Injection Defenses

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

How to keep the text of a visitor as data when SQL, a command, a template or another interpreter reads it.

## Parameterized Query

Sends the value to the database apart from the SQL, so the value never becomes part of the command.

**Form**

```python
db.execute("SELECT columns FROM table WHERE column = ?", (value,))
```

**Example**

```python
person = db.execute("SELECT * FROM people WHERE name = ?", (name,)).fetchone()
```

**Caution:** A parameter replaces a value only. It does not work for the name of a table or a column, or for a direction such as `DESC`.

**Learn:** [SQL Injection in the Portal](../../modules/m02/sql-injection-in-the-portal/README.md) · [Documentation](https://docs.python.org/3/library/sqlite3.html)

## SQL Identifier Allowlist

Lets the visitor choose a key, while the SQL of each choice stays in the code. Use it for the parts that cannot be parameters.

**Form**

```python
ALLOWED = {"key of the visitor": "SQL of the code"}
query = f"SELECT columns FROM table ORDER BY {ALLOWED[key]}"
```

**Example**

```python
# The name of a column cannot be a parameter, so the visitor chooses a key and the code has the SQL.
SORTS = {"number": "id", "item": "item, id", "price": "price, id"}
```

**Caution:** Refuse an unknown key before the query, for example with `Literal` in the route. Never use the text of the visitor when the key is not found.

**Learn:** [SQL Injection in the Portal](../../modules/m02/sql-injection-in-the-portal/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)

## LIKE Wildcard Escape

Makes `%` and `_` common characters in a search, so that people find the text that they typed.

**Form**

```sql
SELECT columns FROM table WHERE column LIKE :text ESCAPE '\'
```

**Example**

```python
def as_text(search: str) -> str:
    """In LIKE, % and _ are wildcards. The backslash turns them into common characters."""
    return re.sub(r"([\\%_])", r"\\\1", search)
```

**Caution:** The value still goes as a parameter. This closes a wrong search, not an injection, and without `ESCAPE` SQLite gives the backslash no special meaning.

**Learn:** [SQL Injection in the Portal](../../modules/m02/sql-injection-in-the-portal/README.md) · [Documentation](https://www.sqlite.org/lang_expr.html)

## Input Validation

Says at the border which type, limits, choices and length are accepted, and refuses the rest.

**Form**

```python
Name = Annotated[type, Path(ge=smallest, le=largest)]
text: Annotated[str, Form(max_length=longest)]
choice: Literal["first", "second"]
```

**Example**

```python
# The largest whole number that SQLite keeps. Anything outside these limits is refused with 422.
OrderId = Annotated[int, Path(ge=1, le=2**63 - 1)]
```

**Caution:** It stops no injection by itself. `O'Brien` is a valid name, and a query that joins texts still breaks with it.

**Learn:** [Validating at the Border](../../modules/m02/validating-at-the-border/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)

## subprocess.run Without a Shell

Calls another program with a list of arguments, so that no shell reads the text of the visitor.

**Form**

```python
subprocess.run([program, argument], capture_output=True, text=True, timeout=seconds)
```

**Example**

```python
subprocess.run([sys.executable, str(PROGRAM), "--", text], capture_output=True, text=True, timeout=10)
```

**Caution:** On Windows, a `.bat` or `.cmd` file may start a shell even with a list. Prefer a library when one does the same work.

**Learn:** [Running System Commands](../../modules/m02/running-system-commands/README.md) · [Documentation](https://docs.python.org/3/library/subprocess.html)

## End of Options (--)

Tells the called program that everything after it is a value, even a text that starts with a hyphen.

**Form**

```text
program --option -- value
```

**Example**

```text
python labels.py --every-company       the visitor turned on an option of the staff
python labels.py -- --every-company    the program looks for a label with this text
```

**Caution:** It is a convention, and some programs do not follow it. Test yours, and refuse values that start with `-` when it does not.

**Learn:** [Running System Commands](../../modules/m02/running-system-commands/README.md) · [Documentation](https://pubs.opengroup.org/onlinepubs/9799919799/basedefs/V1_chap12.html)

## Text Replacement Instead of a Template

Gives a person one name to use in a text, without giving a template language that runs on your server.

**Form**

```python
text.replace("{{ name }}", value)
```

**Example**

```python
def read_greeting(text: str, company: str) -> str:
    """The only thing that a greeting can do is to show the company."""
    return text.replace("{{ company }}", company)
```

**Caution:** A sandbox reduces the damage of a template written by a visitor, and does not remove the cause. `str.format` is not an exit either: it reads attributes.

**Learn:** [Templates from Users](../../modules/m02/templates-from-users/README.md) · [Documentation](https://jinja.palletsprojects.com/en/stable/sandbox/)

## json.loads Instead of pickle.loads

Reads data that came from outside in a format that cannot ask for a function call.

**Form**

```python
data = json.loads(content)
```

**Example**

```python
saved = json.loads(content)
if not isinstance(saved, dict) or set(saved) != {"search", "sort"}:
    raise ValueError("wrong fields")
```

**Caution:** JSON removes the code, and not the wrong values. Check the fields, the types and the size after reading. A check after `pickle.loads` is too late.

**Learn:** [Unsafe Deserialization](../../modules/m02/unsafe-deserialization/README.md) · [Documentation](https://docs.python.org/3/library/pickle.html)

## ReDoS-Safe Regular Expression

Divides each text in only one way, so that an input that almost matches cannot keep the processor busy.

**Form**

```text
slow: a repetition inside another, where the separator is optional    ([0-9]+[ -]?)+
fast: one repetition, with a maximum                                  [0-9][0-9 -]{2,18}[0-9]
```

**Example**

```python
PHONE = re.compile(r"[0-9][0-9 -]{2,18}[0-9]")
valid = PHONE.fullmatch(phone) is not None
```

**Caution:** Limit the length before the expression, and measure with a wrong character at the end. Good inputs match at once and hide the problem.

**Learn:** [Slow Regular Expressions](../../modules/m02/slow-regular-expressions/README.md) · [Documentation](https://community.owasp.org/attacks/Regular_expression_Denial_of_Service_-_ReDoS)

---

[Guide](../../README.md) · [Reference](../README.md) · [Previous: Threats and Risk](../threats-and-risk/README.md) · [Next: Passwords and Login](../passwords-and-login/README.md)

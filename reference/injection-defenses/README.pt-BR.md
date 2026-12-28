# Defesas contra injeção

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Como manter o texto de um visitante como dado quando SQL, um comando, um template ou outro interpretador o lê.

## Parameterized Query

Envia o valor ao banco separado do SQL, então o valor nunca vira parte do comando.

**Forma**

```python
db.execute("SELECT columns FROM table WHERE column = ?", (value,))
```

**Exemplo**

```python
person = db.execute("SELECT * FROM people WHERE name = ?", (name,)).fetchone()
```

**Cuidado:** Um parâmetro substitui só um valor. Ele não serve para o nome de uma tabela ou coluna, nem para uma direção como `DESC`.

**Aprenda:** [Injeção de SQL no portal](../../modules/m02/sql-injection-in-the-portal/README.pt-BR.md) · [Documentação](https://docs.python.org/3/library/sqlite3.html)

## SQL Identifier Allowlist

Deixa o visitante escolher uma chave, enquanto o SQL de cada opção fica no código. Use para as partes que não podem ser parâmetros.

**Forma**

```python
ALLOWED = {"key of the visitor": "SQL of the code"}
query = f"SELECT columns FROM table ORDER BY {ALLOWED[key]}"
```

**Exemplo**

```python
# The name of a column cannot be a parameter, so the visitor chooses a key and the code has the SQL.
SORTS = {"number": "id", "item": "item, id", "price": "price, id"}
```

**Cuidado:** Recuse uma chave desconhecida antes da consulta, por exemplo com `Literal` na rota. Nunca use o texto do visitante quando a chave não é encontrada.

**Aprenda:** [Injeção de SQL no portal](../../modules/m02/sql-injection-in-the-portal/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)

## LIKE Wildcard Escape

Faz de `%` e `_` caracteres comuns em uma busca, para as pessoas acharem o texto que digitaram.

**Forma**

```sql
SELECT columns FROM table WHERE column LIKE :text ESCAPE '\'
```

**Exemplo**

```python
def as_text(search: str) -> str:
    """In LIKE, % and _ are wildcards. The backslash turns them into common characters."""
    return re.sub(r"([\\%_])", r"\\\1", search)
```

**Cuidado:** O valor continua indo como parâmetro. Isto corrige uma busca errada, não uma injeção, e sem `ESCAPE` o SQLite não dá nenhum sentido especial à barra invertida.

**Aprenda:** [Injeção de SQL no portal](../../modules/m02/sql-injection-in-the-portal/README.pt-BR.md) · [Documentação](https://www.sqlite.org/lang_expr.html)

## Input Validation

Diz na fronteira que tipo, limites, escolhas e tamanho são aceitos, e recusa o resto.

**Forma**

```python
Name = Annotated[type, Path(ge=smallest, le=largest)]
text: Annotated[str, Form(max_length=longest)]
choice: Literal["first", "second"]
```

**Exemplo**

```python
# The largest whole number that SQLite keeps. Anything outside these limits is refused with 422.
OrderId = Annotated[int, Path(ge=1, le=2**63 - 1)]
```

**Cuidado:** Sozinha, ela não impede nenhuma injeção. `O'Brien` é um nome válido, e uma consulta que junta textos ainda quebra com ele.

**Aprenda:** [Validar na fronteira](../../modules/m02/validating-at-the-border/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)

## subprocess.run Without a Shell

Chama outro programa com uma lista de argumentos, para nenhum shell ler o texto do visitante.

**Forma**

```python
subprocess.run([program, argument], capture_output=True, text=True, timeout=seconds)
```

**Exemplo**

```python
subprocess.run([sys.executable, str(PROGRAM), "--", text], capture_output=True, text=True, timeout=10)
```

**Cuidado:** No Windows, um arquivo `.bat` ou `.cmd` pode iniciar um shell mesmo com uma lista. Prefira uma biblioteca quando ela faz o mesmo trabalho.

**Aprenda:** [Executar comandos do sistema](../../modules/m02/running-system-commands/README.pt-BR.md) · [Documentação](https://docs.python.org/3/library/subprocess.html)

## End of Options (--)

Diz ao programa chamado que tudo depois dele é um valor, mesmo um texto que começa com hífen.

**Forma**

```text
program --option -- value
```

**Exemplo**

```text
python labels.py --every-company       the visitor turned on an option of the staff
python labels.py -- --every-company    the program looks for a label with this text
```

**Cuidado:** É uma convenção, e alguns programas não a seguem. Teste o seu, e recuse valores que começam com `-` quando ele não segue.

**Aprenda:** [Executar comandos do sistema](../../modules/m02/running-system-commands/README.pt-BR.md) · [Documentação](https://pubs.opengroup.org/onlinepubs/9799919799/basedefs/V1_chap12.html)

## Text Replacement Instead of a Template

Dá a uma pessoa um nome para usar em um texto, sem dar uma linguagem de template que executa no seu servidor.

**Forma**

```python
text.replace("{{ name }}", value)
```

**Exemplo**

```python
def read_greeting(text: str, company: str) -> str:
    """The only thing that a greeting can do is to show the company."""
    return text.replace("{{ company }}", company)
```

**Cuidado:** Uma sandbox reduz o dano de um template escrito por um visitante, e não tira a causa. `str.format` também não é uma saída: ele lê atributos.

**Aprenda:** [Templates vindos de usuários](../../modules/m02/templates-from-users/README.pt-BR.md) · [Documentação](https://jinja.palletsprojects.com/en/stable/sandbox/)

## json.loads Instead of pickle.loads

Lê dados que vieram de fora em um formato que não consegue pedir a chamada de uma função.

**Forma**

```python
data = json.loads(content)
```

**Exemplo**

```python
saved = json.loads(content)
if not isinstance(saved, dict) or set(saved) != {"search", "sort"}:
    raise ValueError("wrong fields")
```

**Cuidado:** O JSON tira o código, e não os valores errados. Confira os campos, os tipos e o tamanho depois de ler. Uma conferência depois de `pickle.loads` chega tarde.

**Aprenda:** [Desserialização insegura](../../modules/m02/unsafe-deserialization/README.pt-BR.md) · [Documentação](https://docs.python.org/3/library/pickle.html)

## ReDoS-Safe Regular Expression

Divide cada texto de um só jeito, para uma entrada que quase casa não conseguir ocupar o processador.

**Forma**

```text
slow: a repetition inside another, where the separator is optional    ([0-9]+[ -]?)+
fast: one repetition, with a maximum                                  [0-9][0-9 -]{2,18}[0-9]
```

**Exemplo**

```python
PHONE = re.compile(r"[0-9][0-9 -]{2,18}[0-9]")
valid = PHONE.fullmatch(phone) is not None
```

**Cuidado:** Limite o tamanho antes da expressão, e meça com um caractere errado no fim. Entradas boas casam logo e escondem o problema.

**Aprenda:** [Expressões regulares lentas](../../modules/m02/slow-regular-expressions/README.pt-BR.md) · [Documentação](https://community.owasp.org/attacks/Regular_expression_Denial_of_Service_-_ReDoS)

---

[Guia](../../docs/localized/README.pt-BR.md) · [Referência](../README.pt-BR.md) · [Anterior: Ameaças e risco](../threats-and-risk/README.pt-BR.md) · [Próxima: Senhas e login](../passwords-and-login/README.pt-BR.md)

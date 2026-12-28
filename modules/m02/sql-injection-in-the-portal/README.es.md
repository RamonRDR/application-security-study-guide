# Inyección de SQL en el portal

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Demostrar y corregir la inyección en la búsqueda, incluidas las partes que no pueden ser parámetros

## Prerrequisitos

[Validar en la frontera](../validating-at-the-border/README.es.md). Para repasar los parámetros, mira [consultas parametrizadas](https://github.com/RamonRDR/sql-study-guide/blob/v1.0.1/modules/m10/parameterized-queries/README.es.md), que es opcional.

## Conceptos

La búsqueda del portal pone el texto del visitante entre dos comillas:

```sql
SELECT * FROM orders WHERE company = :company AND item LIKE '%tape%' ORDER BY id
```

La primera condición es la regla que separa las empresas. Si el visitante cierra la comilla, el resto del texto es SQL, y la regla se puede anular. Así que este fallo no trata de la búsqueda: da acceso a todo lo que la consulta alcanza.

Una consulta tiene tres tipos de partes, y cada uno necesita su propia defensa:

| Parte | Ejemplo | Defensa |
|---|---|---|
| Un valor | El artículo | Un parámetro |
| Un patrón | `%` y `_` en `LIKE` | Un parámetro, con los comodines escapados |
| Un trozo de SQL | La columna de `ORDER BY` | Una lista fija en el código, y el visitante solo elige |

## Ejemplos

Inicia el portal, entra como `ana` en `http://127.0.0.1:8000` y busca este texto:

```text
' OR 1 = 1 --
```

La comilla cierra el valor, `OR 1 = 1` es verdadero para toda fila, y `--` convierte el resto en un comentario. Escribe la demostración como una prueba, en `tests/test_security.py`:

```python
def test_the_search_is_only_text(log_in):
    ana = log_in("ana")
    for search in ("' OR 1 = 1 --", "'"):
        answer = ana.get("/orders", params={"search": search})
        assert answer.status_code == 200
        assert "Vale Verde" not in answer.text
```

Ahora corrige la causa, en `orders`, y borra el comentario del fallo. La f-string conserva solo `rule`, que escribió el código:

```python
    query = f"SELECT * FROM orders WHERE {rule} AND item LIKE :search ORDER BY id"
    found = db.execute(query, {"company": person["company"], "search": f"%{search}%"}).fetchall()
```

```bash
python -m pytest -q tests/test_security.py
python ../application-security-study-guide/practice/check.py sql-in-the-search
```

## Resultados esperados

Antes de la corrección, Ana ve los cuatro pedidos, con los precios de Bruno. La prueba falla por ese motivo. La salida está resumida:

```text
E             'Vale Verde' is contained here:
E               ></td><td>Vale Verde</td><td>Wooden pallets</td><td>48000</td><td>approved</td></tr>
```

Después de ella, la misma búsqueda no encuentra nada, porque ningún artículo tiene ese texto, y el verificador muestra `0 problem(s)`. La comilla sola también deja de causar un error.

Falta una cosa. Busca `%`: Ana ve todos sus pedidos, aunque ningún artículo tiene un signo de porcentaje. No es una filtración, porque la regla de la empresa sigue valiendo. Pero la búsqueda promete buscar un texto. En SQLite, [`ESCAPE` elige un carácter](https://www.sqlite.org/lang_expr.html) que convierte los comodines en caracteres comunes. Encima de `find_order`, agrega:

```python
def as_text(search: str) -> str:
    """In LIKE, % and _ are wildcards. The backslash turns them into common characters."""
    return re.sub(r"([\\%_])", r"\\\1", search)
```

Y úsala en la consulta:

```python
    query = f"SELECT * FROM orders WHERE {rule} AND item LIKE :search ESCAPE '\\' ORDER BY id"
    found = db.execute(query, {"company": person["company"], "search": f"%{as_text(search)}%"}).fetchall()
```

## Errores comunes

Quitar palabras como `OR` y `UNION`: el verificador prueba `' or/**/2>1 --`, en minúsculas y sin espacios, y funciona. Un artículo llamado `ORANGE LABELS` también deja de encontrarse. Duplicar las comillas a mano: es fácil olvidarlo en una consulta, y el parámetro nunca olvida. Creer que un parámetro sirve en cualquier lugar: ocupa el lugar de un valor, nunca de una columna o tabla.

## Seguridad

La condición `1 = 1` solo muestra más filas. Nunca demuestres una inyección con un comando que cambie o borre datos. En un sistema de otra persona, ni siquiera la comilla está permitida sin autorización.

## Actividad guiada

Los empleados quieren ordenar la lista por `number`, `item` o `price`, con la dirección `/orders?sort=price`.

1. Un colega sugiere `ORDER BY :sort`, "porque los parámetros son seguros". Predice qué muestra la lista y por qué.
2. Escribe una prueba para una opción buena y para `price DESC`, que debe recibir 422.
3. Impleméntalo con un diccionario que va de la opción al SQL. Agrega también una prueba para los comodines.

Compara con la [respuesta](../answers/README.es.md#inyección-de-sql-en-el-portal).

## Resumen

Los valores van en parámetros. Los comodines de `LIKE` se escapan. Las columnas y direcciones vienen de una lista fija en el código. Un filtro de palabras reconoce un ataque; la separación corrige la causa.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Validar en la frontera](../validating-at-the-border/README.es.md) · [Siguiente: Ejecutar comandos del sistema](../running-system-commands/README.es.md)

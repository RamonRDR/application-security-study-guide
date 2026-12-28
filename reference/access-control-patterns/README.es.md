# Patrones de control de acceso

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Cómo decide un servicio quién puede usar cada función, registro y campo, y rechaza cuando ninguna regla dice que sí.

## Object-Level Authorization

Compara cada registro con la persona que pide. Sin esto, cambiar un número en la dirección abre los datos de otra persona, un fallo conocido como IDOR o BOLA.

**Forma**

```sql
SELECT columns FROM table WHERE id = :id AND owner = :person_of_the_session
```

**Ejemplo**

```python
order: sqlite3.Row | None = self.db.execute(
    f"SELECT * FROM orders WHERE {self.rule} AND id = :id", {"company": self.company, "id": order_id}).fetchone()  # nosec B608
if order is None:
    raise HTTPException(404, "No such order")
```

**Cuidado:** Comprueba cada puerta del registro: la página, los comentarios, los documentos y cada cambio. Un 404 para "no es tuyo" y "no existe" no confirma el número.

**Aprende:** [El pedido de otra persona](../../modules/m04/the-order-of-someone-else/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html)

## Function-Level Authorization

Comprueba el rol en el servidor antes de que una función se ejecute, y no solo cuando se dibuja el menú.

**Forma**

```python
if person["role"] not in roles_of_this_function:
    raise HTTPException(403, "You may not do this")
```

**Ejemplo**

```python
RULES = {
    "POST /orders/{order_id}/price": SUPPLIER,
    "POST /orders/{order_id}/approval": STAFF,
}
```

**Cuidado:** Un botón oculto no es un permiso. Prueba la dirección directamente, con una cuenta del rol equivocado.

**Aprende:** [Funciones que solo oculta el menú](../../modules/m04/functions-hidden-by-the-menu/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)

## Default Deny Policy

Mantiene las reglas en una tabla, la lee antes de cada función y rechaza una dirección que no está ahí. Una regla olvidada se convierte en una puerta cerrada.

**Forma**

```python
app = FastAPI(dependencies=[Depends(check_every_request)])
```

**Ejemplo**

```python
if rule is None or person["role"] not in rule:
    raise HTTPException(403, "You may not do this")
```

**Cuidado:** No agregues "permitir cuando no hay regla" para que pase una prueba. La tabla responde quién puede usar la dirección, y no qué registros alcanza esa persona.

**Aprende:** [Un solo lugar para decidir](../../modules/m04/one-place-to-decide/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)

## Form Field Allowlist

Nombra los campos que un formulario puede cambiar, para que un campo de más como `role` no tenga efecto. El fallo se conoce como mass assignment.

**Forma**

```sql
UPDATE table SET allowed_1 = :a, allowed_2 = :b WHERE id = :person_of_the_session
```

**Ejemplo**

```python
db.execute("UPDATE people SET phone = ?, greeting = ? WHERE id = ?", (phone, greeting, person["id"]))
```

**Cuidado:** Una lista de campos prohibidos olvida la próxima columna. Nunca copies un formulario entero a un registro.

**Aprende:** [Campos que nadie debería enviar](../../modules/m04/fields-nobody-should-send/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Mass_Assignment_Cheat_Sheet.html)

## Response Field Allowlist

Nombra las columnas que una respuesta puede mostrar, para que una columna nueva no salga del sistema por sí sola.

**Forma**

```sql
SELECT shown_1, shown_2 FROM table
```

**Ejemplo**

```python
def every_order(db: sqlite3.Connection) -> list[sqlite3.Row]:
    """For the accounting system, which has no company. The columns are listed, so a new one does not leave."""
    return db.execute("SELECT id, company, item, price, status FROM orders ORDER BY id").fetchall()
```

**Cuidado:** Ocultar un campo en la página no basta: quien lee la respuesta lo ve. Mira el JSON, y no solo la pantalla.

**Aprende:** [Campos que nadie debería enviar](../../modules/m04/fields-nobody-should-send/README.es.md) · [Documentación](https://api-security.owasp.org/editions/2023/en/0xa3-broken-object-property-level-authorization/)

## Tenant Filter

Pone la empresa en cada consulta de una tabla compartida, en una clase que ya sabe quién pregunta. Olvidarla se vuelve difícil.

**Forma**

```sql
SELECT columns FROM shared_table WHERE company = :company_of_the_session AND other_conditions
```

**Ejemplo**

```python
self.rule = "1 = 1" if person["role"] == "staff" else "company = :company"
self.company = person["company"]
```

**Cuidado:** La empresa viene de la sesión, y nunca del formulario ni de la dirección. Ponle un nombre a cada excepción, como el feed del sistema de contabilidad.

**Aprende:** [Separar las empresas](../../modules/m04/separating-companies/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Multi_Tenant_Security_Cheat_Sheet.html)

## State Transition Check

Comprueba el estado y lo cambia en un solo comando, para que una petición válida en el momento equivocado no cambie nada.

**Forma**

```sql
UPDATE table SET status = 'next' WHERE id = :id AND status = 'expected'
```

**Ejemplo**

```python
self._change("status = 'approved'", "status = 'open' AND price = :price", {"id": order_id, "price": price},
             "The order changed. Look at it again before you approve it")
```

**Cuidado:** Leer el estado antes y cambiarlo después deja un espacio entre los dos. Mira `rowcount`: cero significa que nada cambió, y la respuesta debe decirlo.

**Aprende:** [Abusar de una regla de negocio](../../modules/m04/abusing-a-business-rule/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Business_Logic_Security_Cheat_Sheet.html)

## Role and Route Test Table

Enumera a mano lo que recibe cada rol en cada dirección, hace una prueba de cada celda y falla cuando una ruta nueva no está en la tabla.

**Forma**

```python
TABLE = [("METHOD", "/path", {"role": {200}, "other role": {403}, "nobody": {401}})]
```

**Ejemplo**

```python
def test_no_address_is_missing_from_the_table(portal: FastAPI) -> None:
    found = {(method, route.path) for route in iter_route_contexts(portal.routes) for method in route.methods or ()}
    assert found == {(method, path) for method, path, _ in TABLE}
```

**Cuidado:** No construyas la tabla a partir de la política: una copia repite sus errores. Las empresas, los campos y los estados necesitan sus propias pruebas.

**Aprende:** [Probar cada rol](../../modules/m04/testing-every-role/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Testing_Automation_Cheat_Sheet.html)

---

[Guía](../../docs/localized/README.es.md) · [Referencia](../README.es.md) · [Anterior: Sesiones y tokens](../sessions-and-tokens/README.es.md) · [Siguiente: Ataques por el navegador](../browser-attacks/README.es.md)

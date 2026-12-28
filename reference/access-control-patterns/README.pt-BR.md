# Padrões de controle de acesso

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Como um serviço decide quem pode usar cada função, registro e campo, e recusa quando nenhuma regra diz sim.

## Object-Level Authorization

Compara cada registro com a pessoa que pede. Sem isso, trocar um número no endereço abre os dados de outra pessoa, uma falha conhecida como IDOR ou BOLA.

**Forma**

```sql
SELECT columns FROM table WHERE id = :id AND owner = :person_of_the_session
```

**Exemplo**

```python
order: sqlite3.Row | None = self.db.execute(
    f"SELECT * FROM orders WHERE {self.rule} AND id = :id", {"company": self.company, "id": order_id}).fetchone()  # nosec B608
if order is None:
    raise HTTPException(404, "No such order")
```

**Cuidado:** Confira toda porta do registro: a página, os comentários, os documentos e cada mudança. Um 404 para "não é seu" e "não existe" não confirma o número.

**Aprenda:** [O pedido de outra pessoa](../../modules/m04/the-order-of-someone-else/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html)

## Function-Level Authorization

Confere o papel no servidor antes de uma função executar, e não só quando o menu é desenhado.

**Forma**

```python
if person["role"] not in roles_of_this_function:
    raise HTTPException(403, "You may not do this")
```

**Exemplo**

```python
RULES = {
    "POST /orders/{order_id}/price": SUPPLIER,
    "POST /orders/{order_id}/approval": STAFF,
}
```

**Cuidado:** Um botão escondido não é uma permissão. Teste o endereço diretamente, com um login do papel errado.

**Aprenda:** [Funções que só o menu esconde](../../modules/m04/functions-hidden-by-the-menu/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)

## Default Deny Policy

Mantém as regras em uma tabela, lê essa tabela antes de cada função e recusa um endereço que não está lá. Uma regra esquecida vira uma porta fechada.

**Forma**

```python
app = FastAPI(dependencies=[Depends(check_every_request)])
```

**Exemplo**

```python
if rule is None or person["role"] not in rule:
    raise HTTPException(403, "You may not do this")
```

**Cuidado:** Não acrescente "permitir quando não há regra" para um teste passar. A tabela responde quem pode usar o endereço, e não quais registros essa pessoa alcança.

**Aprenda:** [Um só lugar para decidir](../../modules/m04/one-place-to-decide/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)

## Form Field Allowlist

Nomeia os campos que um formulário pode mudar, para um campo a mais como `role` não ter efeito. A falha é conhecida como mass assignment.

**Forma**

```sql
UPDATE table SET allowed_1 = :a, allowed_2 = :b WHERE id = :person_of_the_session
```

**Exemplo**

```python
db.execute("UPDATE people SET phone = ?, greeting = ? WHERE id = ?", (phone, greeting, person["id"]))
```

**Cuidado:** Uma lista de campos proibidos esquece a próxima coluna. Nunca copie um formulário inteiro para um registro.

**Aprenda:** [Campos que ninguém deveria enviar](../../modules/m04/fields-nobody-should-send/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Mass_Assignment_Cheat_Sheet.html)

## Response Field Allowlist

Nomeia as colunas que uma resposta pode mostrar, para uma coluna nova não sair do sistema sozinha.

**Forma**

```sql
SELECT shown_1, shown_2 FROM table
```

**Exemplo**

```python
def every_order(db: sqlite3.Connection) -> list[sqlite3.Row]:
    """For the accounting system, which has no company. The columns are listed, so a new one does not leave."""
    return db.execute("SELECT id, company, item, price, status FROM orders ORDER BY id").fetchall()
```

**Cuidado:** Esconder um campo na página não basta: quem lê a resposta o vê. Olhe o JSON, e não só a tela.

**Aprenda:** [Campos que ninguém deveria enviar](../../modules/m04/fields-nobody-should-send/README.pt-BR.md) · [Documentação](https://api-security.owasp.org/editions/2023/en/0xa3-broken-object-property-level-authorization/)

## Tenant Filter

Põe a empresa em toda consulta de uma tabela compartilhada, em uma classe que já sabe quem pergunta. Esquecer fica difícil.

**Forma**

```sql
SELECT columns FROM shared_table WHERE company = :company_of_the_session AND other_conditions
```

**Exemplo**

```python
self.rule = "1 = 1" if person["role"] == "staff" else "company = :company"
self.company = person["company"]
```

**Cuidado:** A empresa vem da sessão, e nunca do formulário nem do endereço. Dê um nome a cada exceção, como o feed do sistema de contabilidade.

**Aprenda:** [Separar as empresas](../../modules/m04/separating-companies/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Multi_Tenant_Security_Cheat_Sheet.html)

## State Transition Check

Confere o estado e o muda em um só comando, para uma requisição válida no momento errado não mudar nada.

**Forma**

```sql
UPDATE table SET status = 'next' WHERE id = :id AND status = 'expected'
```

**Exemplo**

```python
self._change("status = 'approved'", "status = 'open' AND price = :price", {"id": order_id, "price": price},
             "The order changed. Look at it again before you approve it")
```

**Cuidado:** Ler o estado antes e mudar depois deixa um espaço entre os dois. Olhe o `rowcount`: zero quer dizer que nada mudou, e a resposta precisa dizer isso.

**Aprenda:** [Abusar de uma regra de negócio](../../modules/m04/abusing-a-business-rule/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Business_Logic_Security_Cheat_Sheet.html)

## Role and Route Test Table

Lista à mão o que cada papel recebe em cada endereço, faz um teste de cada célula e falha quando uma rota nova não está na tabela.

**Forma**

```python
TABLE = [("METHOD", "/path", {"role": {200}, "other role": {403}, "nobody": {401}})]
```

**Exemplo**

```python
def test_no_address_is_missing_from_the_table(portal: FastAPI) -> None:
    found = {(method, route.path) for route in iter_route_contexts(portal.routes) for method in route.methods or ()}
    assert found == {(method, path) for method, path, _ in TABLE}
```

**Cuidado:** Não monte a tabela a partir da política: uma cópia repete os erros dela. As empresas, os campos e os estados precisam de testes próprios.

**Aprenda:** [Testar cada papel](../../modules/m04/testing-every-role/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Testing_Automation_Cheat_Sheet.html)

---

[Guia](../../docs/localized/README.pt-BR.md) · [Referência](../README.pt-BR.md) · [Anterior: Sessões e tokens](../sessions-and-tokens/README.pt-BR.md) · [Próxima: Ataques pelo navegador](../browser-attacks/README.pt-BR.md)

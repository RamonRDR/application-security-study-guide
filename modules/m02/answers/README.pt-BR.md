# M02: Respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Dados que viram código

1. As três são injeções:

| Lugar | Do código | Do visitante | Interpretador |
|---|---|---|---|
| A consulta em `orders` | Todo o resto | `search`, entre as aspas | SQLite |
| A saudação em `profile` | Nada | O texto inteiro, salvo antes | Jinja2 |
| O comentário em `order.html` | A página em volta | `comment.text`, salvo antes | O navegador |

Este módulo corrige as duas primeiras. A terceira depende de como os navegadores funcionam, e o M05 a corrige. A saudação é o caso extremo: o visitante escreve o template inteiro.

2. Não. `rule` tem um de dois textos, e os dois estão escritos na função. O papel da pessoa só escolhe entre eles.
3. Um item com `;`, como `Boxes; large`, cria uma coluna a mais, e uma quebra de linha cria uma linha a mais. Use o módulo `csv` do Python, que coloca aspas em volta desses valores. Uma boa resposta cita o caractere, o interpretador (o programa que lê as colunas) e um formato que marca os limites.

[Voltar para a aula](../data-that-becomes-code/README.pt-BR.md)

## Validar na fronteira

1. Em `app/partners.py`:

```python
from pydantic import BaseModel, Field

from app.orders import OrderId, find_order
```

```python
class Delivery(BaseModel):
    order: int = Field(ge=1, le=2**63 - 1)
    status: Literal["sent", "delivered"]
```

Em `tracking`, troque `order_id: int` por `order_id: OrderId`. O teste:

```python
def test_the_notice_of_the_carrier_has_a_possible_number(visitor):
    assert visitor.post("/webhooks/deliveries", json={"order": 10**30, "status": "sent"}).status_code == 422
```

2. O guia usa 200 para a saudação, que é uma frase, e 1000 para um comentário, que é um parágrafo. Outros números servem, se o motivo vier do uso. Em `app/people.py`, abaixo de `PHONE` e depois da conferência do telefone:

```python
LONGEST_GREETING = 200
```

```python
    if len(str(form.get("greeting", ""))) > LONGEST_GREETING:
        raise HTTPException(422, "The greeting is too long")
```

Em `app/orders.py`, a função `comment` recebe `text: Annotated[str, Form(max_length=1000)]`. O teste:

```python
def test_long_texts_are_refused(log_in):
    ana = log_in("ana")
    assert ana.post("/profile", data={"greeting": "a" * 201}).status_code == 422
    assert ana.post("/orders/1/comments", data={"text": "a" * 1001}).status_code == 422
```

3. As três. Os 43 testes passam, os dois que esperam o M04 continuam como `xfailed`, e o verificador diz:

```text
problem: sql-in-the-search: the attack still works
problem: greeting-runs-as-a-template: the attack still works
problem: error-with-details: the attack still works
3 flaw(s) attacked, 13 normal use(s): 3 problem(s).
```

O texto `' OR 1 = 1 --` tem 13 caracteres e é uma busca válida. Nos erros, você fechou duas entradas de três. A última aula acha a terceira e explica por que fechar entradas uma por uma não basta.

[Voltar para a aula](../validating-at-the-border/README.pt-BR.md)

## Injeção de SQL no portal

1. É seguro e não ordena. O SQLite recebe o valor `'price'`, um texto igual para toda linha, então a escolha não tem efeito. Nenhum erro aparece, e quem mostra isso é um teste.
2. Para a Ana, a fita (`Packing tape`) custa menos que as caixas (`Paper boxes`):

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

3. Importe `Literal` junto com `Annotated`. Abaixo de `OrderId`:

```python
# The name of a column cannot be a parameter, so the visitor chooses a key and the code has the SQL.
SORTS = {"number": "id", "item": "item, id", "price": "price, id"}
```

A função completa:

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

`Literal` responde 422 a qualquer outro texto, e `SORTS` garante que só SQL do seu código entra na consulta. Em `app/templates/orders.html`, troque o formulário:

```html
<form>
  <label>Item <input name="search" value="{{ search }}" maxlength="100"></label>
  <label>Order by <select name="sort">{% for name in sorts %}<option{% if name == sort %} selected{% endif %}>{{ name }}</option>{% endfor %}</select></label>
  <button>Search</button>
</form>
```

Os 46 testes passam, e o verificador aceita `sql-in-the-search`.

[Voltar para a aula](../sql-injection-in-the-portal/README.pt-BR.md)

## Executar comandos do sistema

1. O visitante escolhe `name`, ao enviar o documento. `folder` tem só o número do pedido, mas a função não sabe disso. O nome `note.txt && echo this also ran` prova o shell. O nome `--version` prova a opção: o `tar` mostra a versão dele e não compacta nada.
2. `cwd` ocupa o lugar do `cd`, e `check=True` transforma uma falha do programa em exceção:

```python
def pack(folder, name):
    subprocess.run(["tar", "-czf", "copy.tar.gz", "--", name], cwd=folder, check=True, timeout=30)
```

3. A biblioteca padrão já faz isso:

```python
def pack(folder, name):
    with tarfile.open(folder / "copy.tar.gz", "w:gz") as copy:
        copy.add(folder / name, arcname=name)
```

Esta é a melhor aqui: ninguém lê uma linha de comando. Nenhuma versão confere se `name` sai da pasta, com `..`, por exemplo. Essa é outra falha, e o M07 trata dela.

[Voltar para a aula](../running-system-commands/README.pt-BR.md)

## Templates vindos de usuários

1. O script mostra:

```text
greeting: Hello, {{ company }}!
  in turns: Hello, 555-0101 Ltd!
  once:     Hello, {{ phone }} Ltd!
greeting: {{ 111 * 111 }} and {{ role }}
  in turns: {{ 111 * 111 }} and {{ role }}
  once:     {{ 111 * 111 }} and {{ role }}
```

2. Um valor virou comando. Na segunda volta, o nome da empresa é lido de novo, e o `{{ phone }}` dele é obedecido. Aqui o dano é pequeno, mas não seria com um segredo entre os valores. `fill_once` lê o texto da saudação uma vez e nunca lê os valores. Nas duas, um nome fora da lista fica como texto.
3. Vantagem: está pronto, lê o texto uma vez e só troca nomes, sem atributos nem contas. Limite: `$` é comum em textos com preços. `substitute` gera `ValueError` com `$5`, e `safe_substitute` o deixa como está. As pessoas também precisam aprender que `$$` significa um `$`. Outro bom limite: as pessoas já conhecem `{{ company }}`, e as saudações salvas parariam de funcionar.

[Voltar para a aula](../templates-from-users/README.pt-BR.md)

## Desserialização insegura

1. Só o terceiro é aceito:

- Com `role`: recusado pela linha dos campos. Um campo que ninguém espera é recusado, não ignorado em silêncio.
- Com `7`: recusado pela linha de `search`, porque não é um texto.
- Com `' OR 1 = 1 --`: aceito, e está certo. É um texto válido. Quem o torna inofensivo é o parâmetro da consulta.
- A lista: recusada pela linha dos campos, porque não é um `dict`.

2. Escreva um texto no formato ISO, com `date.today().isoformat()`, e leia com `date.fromisoformat(...)`, que gera `ValueError` para um texto que não é uma data. Confira antes que o valor é um texto e acrescente `"date"` aos campos esperados. Decida também se uma data no futuro faz sentido.
3. Por exemplo: primeiro, o serviço passa a escrever só JSON. Segundo, um script executado uma vez, naquele disco, lê cada arquivo antigo com pickle, escreve em JSON e passa pela mesma validação. Terceiro, apague os arquivos antigos e o código que lê pickle.

Um bom plano termina sem nenhum `pickle.loads` no serviço, guarda uma cópia até a conversão ser conferida e diz por que os arquivos antigos merecem confiança: só o serviço os escreveu.

[Voltar para a aula](../unsafe-deserialization/README.pt-BR.md)

## Expressões regulares lentas

1. A: sim, de muitíssimos jeitos, porque uma repetição está dentro de outra. B: não, uma repetição lê tudo. C: sim, mas de menos jeitos: só o ponto entre as duas partes se move.
2. Só a A é lenta com estes tamanhos, e o script para cedo. B e C ficam em milésimos de milissegundo.
3. A C também era lenta, e as entradas curtas escondiam isso. Na mesma máquina:

```text
slow [0-9]+[0-9]+
  1000 digits:      2.555 ms
  2000 digits:     10.045 ms
  4000 digits:     40.110 ms
  8000 digits:    162.599 ms
```

O dobro do tamanho custa cerca de quatro vezes mais. É um crescimento menor que o da A, em que dois caracteres fazem isso. Com um limite de 100 caracteres, a C não causa dano. Sem limite, um texto longo causa.

4. A é `[0-9]*`: dígitos, ou nada. C é `[0-9]{2,}`: dois dígitos ou mais. Para ter certeza de que uma expressão nova aceita os mesmos textos, compare as duas com muitos textos curtos. O teste desta aula, em `tests/test_practice_m02.py`, faz isso com todos os textos de até seis caracteres.

[Voltar para a aula](../slow-regular-expressions/README.pt-BR.md)

## Erros que falam demais

1. Um número enorme no endereço de um pedido, um número enorme no aviso da transportadora e um documento com um nome de 300 letras e `.txt`. Os limites de `OrderId` e `Delivery` fecharam os dois primeiros.
2. A causa é o tratamento que mostra os detalhes, não o nome. Com o nome limitado, um disco cheio ou um banco bloqueado mostraria a mesma página. Limitar o nome é bom, e é outro trabalho: o M07 volta aos arquivos. Uma boa resposta dá um erro que nenhuma validação evita.
3. A primeira parece ter dois erros, e o segundo deles nunca aconteceu:

```text
ERROR wrong password for ana
ERROR payment of order 3 refused
ERROR wrong password for 'ana\nERROR payment of order 3 refused'
```

No portal, o framework já tira as quebras de linha de `request.url.path`. O `%r` não depende disso, e é um bom hábito para qualquer valor que um visitante escolheu.

4. Os 48 testes passam, se você escreveu os do guia, e o verificador aceita o módulo:

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py M02
```

```text
3 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

Para comparar no Bash:

```bash
diff -r -x __pycache__ app ../application-security-study-guide/stockgate/0.2/app
```

No PowerShell, compare um arquivo por vez. Este comando não foi executado para esta aula:

```powershell
Compare-Object (Get-Content app/main.py) (Get-Content ../application-security-study-guide/stockgate/0.2/app/main.py)
```

Você vai achar diferenças pequenas: a versão, algumas anotações de tipos, a ordem de poucas linhas e o `maxlength` da página de perfil. Em dois pontos a sua cópia está na frente: a página dos funcionários e o preço depois da aprovação, que você corrigiu no M00 e que as etapas só corrigem na 0.4. A etapa é uma boa solução, não a única.

[Voltar para a aula](../errors-that-say-too-much/README.pt-BR.md)

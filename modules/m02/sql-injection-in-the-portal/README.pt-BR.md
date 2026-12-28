# Injeção de SQL no portal

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Provar e corrigir a injeção na busca, inclusive nas partes que não podem ser parâmetros

## Pré-requisitos

[Validar na fronteira](../validating-at-the-border/README.pt-BR.md). Para revisar os parâmetros, veja [consultas parametrizadas](https://github.com/RamonRDR/sql-study-guide/blob/v1.0.1/modules/m10/parameterized-queries/README.pt-BR.md), que é opcional.

## Conceitos

A busca do portal coloca o texto do visitante entre duas aspas:

```sql
SELECT * FROM orders WHERE company = :company AND item LIKE '%tape%' ORDER BY id
```

A primeira condição é a regra que separa as empresas. Se o visitante fecha a aspa, o resto do texto é SQL, e a regra pode ser anulada. Então esta falha não é sobre a busca: ela dá acesso a tudo o que a consulta alcança.

Uma consulta tem três tipos de partes, e cada um precisa da própria defesa:

| Parte | Exemplo | Defesa |
|---|---|---|
| Um valor | O item | Um parâmetro |
| Um padrão | `%` e `_` no `LIKE` | Um parâmetro, com os curingas escapados |
| Um pedaço de SQL | A coluna do `ORDER BY` | Uma lista fixa no código, e o visitante só escolhe |

## Exemplos

Inicie o portal, entre como `ana` em `http://127.0.0.1:8000` e busque este texto:

```text
' OR 1 = 1 --
```

A aspa fecha o valor, `OR 1 = 1` é verdade para toda linha, e `--` transforma o resto em comentário. Escreva a prova como um teste, em `tests/test_security.py`:

```python
def test_the_search_is_only_text(log_in):
    ana = log_in("ana")
    for search in ("' OR 1 = 1 --", "'"):
        answer = ana.get("/orders", params={"search": search})
        assert answer.status_code == 200
        assert "Vale Verde" not in answer.text
```

Agora corrija a causa, em `orders`, e apague o comentário da falha. A f-string fica só com `rule`, que o código escreveu:

```python
    query = f"SELECT * FROM orders WHERE {rule} AND item LIKE :search ORDER BY id"
    found = db.execute(query, {"company": person["company"], "search": f"%{search}%"}).fetchall()
```

```bash
python -m pytest -q tests/test_security.py
python ../application-security-study-guide/practice/check.py sql-in-the-search
```

## Resultados esperados

Antes da correção, Ana vê os quatro pedidos, com os preços do Bruno. O teste falha por esse motivo. A saída está resumida:

```text
E             'Vale Verde' is contained here:
E               ></td><td>Vale Verde</td><td>Wooden pallets</td><td>48000</td><td>approved</td></tr>
```

Depois dela, a mesma busca não acha nada, porque nenhum item tem esse texto, e o verificador mostra `0 problem(s)`. A aspa sozinha também deixa de causar um erro.

Falta uma coisa. Busque `%`: Ana vê todos os pedidos dela, embora nenhum item tenha um sinal de porcentagem. Não é um vazamento, porque a regra da empresa continua valendo. Mas a busca promete procurar um texto. No SQLite, [`ESCAPE` escolhe um caractere](https://www.sqlite.org/lang_expr.html) que transforma os curingas em caracteres comuns. Acima de `find_order`, acrescente:

```python
def as_text(search: str) -> str:
    """In LIKE, % and _ are wildcards. The backslash turns them into common characters."""
    return re.sub(r"([\\%_])", r"\\\1", search)
```

E use na consulta:

```python
    query = f"SELECT * FROM orders WHERE {rule} AND item LIKE :search ESCAPE '\\' ORDER BY id"
    found = db.execute(query, {"company": person["company"], "search": f"%{as_text(search)}%"}).fetchall()
```

## Erros comuns

Tirar palavras como `OR` e `UNION`: o verificador tenta `' or/**/2>1 --`, em minúsculas e sem espaços, e funciona. Um item chamado `ORANGE LABELS` também deixa de ser encontrado. Dobrar as aspas à mão: é fácil esquecer em uma consulta, e o parâmetro nunca esquece. Achar que um parâmetro serve em qualquer lugar: ele ocupa o lugar de um valor, nunca de uma coluna ou tabela.

## Segurança

A condição `1 = 1` só mostra mais linhas. Nunca prove uma injeção com um comando que muda ou apaga dados. Em um sistema de outra pessoa, nem a aspa é permitida sem autorização.

## Atividade guiada

Os funcionários querem ordenar a lista por `number`, `item` ou `price`, com o endereço `/orders?sort=price`.

1. Um colega sugere `ORDER BY :sort`, "porque parâmetros são seguros". Preveja o que a lista mostra e por quê.
2. Escreva um teste para uma escolha boa e para `price DESC`, que precisa receber 422.
3. Implemente com um dicionário que leva da escolha ao SQL. Acrescente também um teste para os curingas.

Compare com a [resposta](../answers/README.pt-BR.md#injeção-de-sql-no-portal).

## Resumo

Valores vão em parâmetros. Os curingas do `LIKE` são escapados. Colunas e direções vêm de uma lista fixa no código. Um filtro de palavras reconhece um ataque; a separação corrige a causa.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Validar na fronteira](../validating-at-the-border/README.pt-BR.md) · [Próxima: Executar comandos do sistema](../running-system-commands/README.pt-BR.md)

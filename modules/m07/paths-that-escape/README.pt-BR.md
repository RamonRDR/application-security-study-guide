# Caminhos que escapam

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Provar um caminho que sai da pasta e manter todo arquivo dentro dela

## Pré-requisitos

[Receber arquivos](../receiving-files/README.pt-BR.md), com os dois documentos que você enviou. Opcional: [pathlib](https://github.com/RamonRDR/python-study-guide/blob/v2.1.0/standard-library/01-pathlib/README.pt-BR.md) no guia de Python.

## Conceitos

`read_document` junta a pasta do pedido e o nome que veio no endereço. Dois pontos seguidos significam "a pasta de cima", então `../../stockgate.db` sai dos documentos e chega ao banco, com os dados de todas as empresas. Um caminho completo é pior: em Python, juntar uma pasta e `/etc/hostname` [joga a pasta fora](https://docs.python.org/3/library/pathlib.html#operators).

As primeiras correções que as pessoas escrevem olham o texto:

- **Tirar os dois pontos.** O caminho completo não tem nenhum e ainda sai.
- **Conferir se o caminho começa com a pasta.** `documents/1/../../stockgate.db` começa com ela.

O que funciona é perguntar onde o caminho termina de verdade: `resolve()` segue os pontos e os links, e depois `is_relative_to()` diz se o resultado está dentro. Os dois são necessários, nesta ordem.

Há uma ideia mais forte: o texto do visitante nunca vira um caminho. O portal dá a cada arquivo um nome aleatório. Uma tabela guarda o nome que as pessoas veem, e um nome que não existe nela é só um 404. Nomes que um sistema trata de forma especial, como `NUL` no Windows, também deixam de importar. O custo é mais uma tabela, e os documentos antigos precisam mudar de lugar.

## Exemplos

A prova, em `tests/test_security.py`:

```python
def test_a_name_is_never_a_path(portal, log_in):
    ana, folder = log_in("ana"), portal.state.folder
    send(ana, "../../invoice.pdf")
    for name in ("../../stockgate.db", "..\\..\\stockgate.db", str(folder / "stockgate.db")):
        assert ana.get("/orders/1/document", params={"name": name}).status_code == 404
    assert ana.get("/orders/1/document", params={"name": "invoice.pdf"}).content == PDF
```

Primeiro, a correção pequena. Em `read_document`, substitua o comentário da falha, a linha `path =` e a conferência do arquivo:

```python
    folder = (request.app.state.folder / "documents" / str(order_id)).resolve()
    path = (folder / name).resolve()
    if not path.is_relative_to(folder) or not path.is_file():
        raise HTTPException(404, "No such document")
```

Execute os testes: a falha está fechada. Guarde estas linhas para programas que precisam usar um caminho de fora. Agora a mais forte. Em `app/documents.py`, acrescente `import secrets` e `import sqlite3` e ponha estas quatro funções no lugar de `save`:

```python
def save(db: sqlite3.Connection, folder: Path, order_id: int, filename: str, content: bytes) -> None:
    name = shown_name(filename)
    if len(content) > LARGEST:
        raise HTTPException(413, "The document is larger than 5 MB")
    kind = kind_of(content, name)
    if kind is None:
        raise HTTPException(415, "Send a PDF, PNG or JPEG file, with the right end in its name")
    found = [row["name"] for row in db.execute("SELECT name FROM documents WHERE order_id = ?", (order_id,))]
    if len(found) >= MOST:
        raise HTTPException(409, f"This order already has {MOST} documents")
    if name in found:
        raise HTTPException(409, "This order already has a document with this name")
    keep(db, folder, order_id, name, kind, content)


def keep(db: sqlite3.Connection, folder: Path, order_id: int, name: str, kind: str, content: bytes) -> None:
    identifier = secrets.token_hex(16)
    db.execute("INSERT INTO documents (id, order_id, name, kind) VALUES (?, ?, ?, ?)",
               (identifier, order_id, name, kind))
    (folder / "documents" / identifier).write_bytes(content)


def find(db: sqlite3.Connection, folder: Path, order_id: int, name: str) -> tuple[Path, str]:
    """Return the file and its kind. The name of the visitor is compared in the table, and never becomes a path."""
    row = db.execute("SELECT id, kind FROM documents WHERE order_id = ? AND name = ?", (order_id, name)).fetchone()
    if row is None:
        raise HTTPException(404, "No such document")
    return folder / "documents" / row["id"], row["kind"]


def move_old(db: sqlite3.Connection, folder: Path) -> list[Path]:
    """Copy the documents of an earlier stage, which are in one folder for each order. Return the old files."""
    old = [path for path in (folder / "documents").glob("*/*") if path.parent.name.isdecimal() and path.is_file()]
    for path in old:
        content = path.read_bytes()
        keep(db, folder, int(path.parent.name), path.name, kind_of(content, path.name) or UNKNOWN, content)
    return old
```

Em `app/orders.py`, mude as duas funções e tire `HTTPException` do import:

```python
@router.post("/orders/{order_id}/documents")
def add_document(request: Request, db: Database, mine: MyOrders, order_id: OrderId, document: UploadFile) -> Response:
    mine.find(order_id)
    # One byte more than the limit is enough to know that it is too large.
    content = document.file.read(documents.LARGEST + 1)
    documents.save(db, request.app.state.folder, order_id, document.filename or "", content)
    return go_to(f"/orders/{order_id}")


@router.get("/orders/{order_id}/document")
def read_document(request: Request, db: Database, mine: MyOrders, order_id: OrderId, name: str) -> Response:
    mine.find(order_id)
    path, kind = documents.find(db, request.app.state.folder, order_id, name)
    # `filename` makes it an attachment: the browser saves the file, and never opens it as a page of the portal.
    return FileResponse(path, media_type=kind, filename=name)
```

No fim de `order_page`, os nomes vêm da tabela. Estas linhas substituem as de `folder`, `documents` e `return`:

```python
    names = [row["name"] for row in db.execute("SELECT name FROM documents WHERE order_id = ? ORDER BY name", (order_id,))]
    return pages.TemplateResponse(request, "order.html", {
        "person": person, "order": order, "comments": comments, "documents": names})
```

Em `app/database.py`, mude o import para `from app import clock, documents`, ponha isto abaixo de `TABLES` e mude `FORMAT` para 6:

```python
DOCUMENTS = """CREATE TABLE documents (id TEXT PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders,
                        name TEXT NOT NULL, kind TEXT NOT NULL, UNIQUE (order_id, name));"""
```

A função `upgrade` tem um começo novo, uma etapa nova antes de `if version != FORMAT` e um fim novo, fora do `with`:

```python
def upgrade(connection: sqlite3.Connection, folder: Path) -> None:
    """Bring the data of an earlier stage to this one in one transaction: all of it, or nothing."""
    old: list[Path] = []
```

```python
        if version == 5:
            connection.execute(DOCUMENTS)
            old = documents.move_old(connection, folder)
            version = 6
```

```python
    # The files are not part of the transaction, so the old ones leave only after it.
    for path in old:
        path.unlink()
```

Em `prepare`, chame `upgrade(connection, folder)` e use `TABLES + DOCUMENTS +` no lugar de `TABLES +`. Se o programa parar no meio, os arquivos antigos ainda estão lá, e o próximo início faz tudo de novo. Acrescente o teste da mudança:

```python
def test_old_documents_move_without_loss(portal, log_in):
    folder = portal.state.folder / "documents" / "1"
    folder.mkdir()
    (folder / "invoice.pdf").write_bytes(PDF)
    (folder / "page.html").write_bytes(PAGE)
    with closing(connect(portal.state.folder)) as db, db:
        db.execute("DROP TABLE documents")
        db.execute("PRAGMA user_version = 5")
    prepare(portal.state.folder)
    ana = log_in("ana")
    old = [ana.get("/orders/1/document", params={"name": name}) for name in ("invoice.pdf", "page.html")]
    assert [answer.content for answer in old] == [PDF, PAGE]
    assert [answer.headers["content-type"] for answer in old] == ["application/pdf", "application/octet-stream"]
    assert not list(folder.iterdir())
```

O seu teste `test_an_old_password_is_protected_before_the_login` monta dados de uma etapa anterior, que não tinha essa tabela. Acrescente esta linha a ele, acima da de `PRAGMA user_version = 3`:

```python
        db.execute("DROP TABLE documents")
```

Execute os testes. Depois pare o portal, faça uma cópia dos seus dados e inicie de novo:

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py file-outside-the-folder
cp -r data data-before
python -m app
```

## Resultados esperados

Antes da correção, o portal envia o banco:

```text
E           AssertionError: assert 200 == 404
```

Depois dela, os testes passam, e o verificador não encontra problema. O pedido 1 ainda mostra os dois documentos. Em `data/documents`, cada um agora tem um nome como este, e a pasta `1` está vazia:

```text
5f04cc53edf85eff1ec36defd3e10b13
```

Depois de conferir os documentos, apague `data-before`.

## Erros comuns

"table documents already exists": falta a linha `DROP TABLE documents` em um teste que monta dados antigos. "missing 1 required positional argument: 'folder'": `prepare` ainda chama `upgrade` sem ele. Chamar `is_relative_to` sem `resolve`: ele compara textos e não entende os dois pontos. Apagar os arquivos antigos dentro da transação: se ela falha, a tabela volta e os arquivos não.

## Segurança

A prova lê o banco da sua própria prática, e nada mais é necessário. Não colete outros arquivos da máquina para parecer pior. Em um relatório real, um arquivo inofensivo fora da pasta basta.

## Atividade guiada

1. Um colega resolve o caminho e depois escreve `str(path).startswith(str(folder))`. Com a pasta `documents/1`, encontre um caminho que passa e não deveria. Quando isso importa em um portal com muitos pedidos?
2. Em que ordem `keep` escreve a linha e o arquivo? Diga o que sobra se o disco estiver cheio na segunda etapa e o que sobraria na ordem contrária.
3. O identificador do arquivo é aleatório e longo. O portal pode agora oferecer `/documents/IDENTIFIER` sem perguntar quem está ali?

Compare com a [resposta](../answers/README.pt-BR.md#caminhos-que-escapam).

## Resumo

Um nome de fora pode ser um caminho. Se você precisa usá-lo, resolva primeiro e depois confira se está dentro. Melhor: escolha você o nome do arquivo e guarde o outro como texto em uma tabela. Mude dados antigos em etapas que podem ser repetidas e apague a cópia antiga por último.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Receber arquivos](../receiving-files/README.pt-BR.md) · [Próxima: Arquivos compactados](../archives-and-their-contents/README.pt-BR.md)

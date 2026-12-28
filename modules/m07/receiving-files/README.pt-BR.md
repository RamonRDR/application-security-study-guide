# Receber arquivos

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Aceitar documentos pelo conteúdo e pelo tamanho e nunca abri-los como páginas

## Pré-requisitos

[Guardar menos dados pessoais](../../m06/keeping-less-personal-data/README.pt-BR.md) e a sua pasta `my-stockgate`, com as correções do M06. **Não** apague a pasta `data` neste módulo. Opcional: [formulários e multipart](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m03/forms-and-multipart/README.pt-BR.md) no guia de HTTP.

## Conceitos

O portal espera uma nota fiscal e aceita qualquer coisa. A Ana envia uma página, `invoice.html`. A Carla clica nela, e o navegador a mostra no endereço do portal. A política do M05 para os scripts dela, mas não o texto: "A sua sessão terminou. Ligue para 555-0666". A Carla não tem motivo para duvidar.

Quem diz o que um arquivo é? São três vozes, e o visitante escreve todas:

- **O tipo**, no cabeçalho `Content-Type` do formulário. É um texto que qualquer programa muda, então nem o lemos.
- **O fim do nome.** Ele decide que programa abre o arquivo no computador da Carla.
- **Os primeiros bytes.** Um PDF começa com `%PDF-`. É mais difícil errá-los por acidente, e é fácil escrevê-los de propósito.

Então aceitamos uma lista curta de tipos e pedimos que os primeiros bytes e o fim do nome concordem. Isso é para quem envia. Para quem lê, há outra defesa, que funciona mesmo quando a primeira falha: a resposta diz [`Content-Disposition: attachment`](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Disposition), e o navegador salva o arquivo e não o mostra como página. Com o `nosniff`, do M05, ele também não adivinha outro tipo.

Um disco também acaba. Limitamos o tamanho, o número de documentos de um pedido, e um nome a um documento, para ninguém trocar uma nota fiscal em silêncio.

## Exemplos

Crie um arquivo `page.html` com esta linha, inicie o portal, envie-o como `ana` no pedido 1 e clique no nome dele. Envie também um PDF pequeno seu, sem nada privado. A próxima aula usa os dois:

```html
<h1>Your session ended</h1><p>Call 555-0666</p>
```

A prova, em `tests/test_security.py`:

```python
PDF = b"%PDF-1.7 practice"
PAGE = b"<h1>Your session ended</h1>"


def send(person, name, content=PDF):
    return person.post("/orders/1/documents", files={"document": (name, content)}).status_code


@pytest.mark.parametrize("name, content, status", [
    ("invoice.pdf", PDF, 200), ("photo.PNG", b"\x89PNG\r\n\x1a\n practice", 200),
    ("page.html", PAGE, 415), ("invoice.pdf", PAGE, 415), ("page.html", PDF, 415),
])
def test_the_content_and_the_name_decide(log_in, name, content, status):
    assert send(log_in("ana"), name, content) == status


def test_a_document_is_a_file_to_save(log_in):
    ana = log_in("ana")
    send(ana, "invoice.pdf")
    headers = ana.get("/orders/1/document", params={"name": "invoice.pdf"}).headers
    assert headers.get("content-disposition") == 'attachment; filename="invoice.pdf"'
```

Crie `app/documents.py`:

```python
"""Documents: checked by their content, and always sent as a file to save."""
import re
from pathlib import Path

from fastapi import HTTPException

LARGEST = 5 * 1024 * 1024
MOST = 20
# How each kind begins, and the ends that its name may have.
KINDS = {
    "application/pdf": (b"%PDF-", (".pdf",)),
    "image/png": (b"\x89PNG\r\n\x1a\n", (".png",)),
    "image/jpeg": (b"\xff\xd8\xff", (".jpg", ".jpeg")),
}
# A document of an earlier stage may be of any kind. This one says only "bytes".
UNKNOWN = "application/octet-stream"


def shown_name(filename: str) -> str:
    """The name that people see, without folders and Windows drives."""
    name = re.split(r"[/\\:]", filename)[-1].strip()
    if not 1 <= len(name) <= 100 or not name.isprintable():
        raise HTTPException(422, "The name of the document needs 1 to 100 common characters")
    return name


def kind_of(content: bytes, name: str) -> str | None:
    """The content decides. The type that the browser sent is not even read, because the visitor writes it."""
    for kind, (start, ends) in KINDS.items():
        if content.startswith(start) and name.lower().endswith(ends):
            return kind
    return None


def save(folder: Path, filename: str, content: bytes) -> None:
    name = shown_name(filename)
    if len(content) > LARGEST:
        raise HTTPException(413, "The document is larger than 5 MB")
    if kind_of(content, name) is None:
        raise HTTPException(415, "Send a PDF, PNG or JPEG file, with the right end in its name")
    found = [path.name for path in folder.iterdir()]
    if len(found) >= MOST:
        raise HTTPException(409, f"This order already has {MOST} documents")
    if name in found:
        raise HTTPException(409, "This order already has a document with this name")
    (folder / name).write_bytes(content)
```

Em `app/orders.py`, acrescente `from app import documents` e apague `import re` e a função `only_name`. Em `add_document`, as linhas depois de `folder.mkdir(exist_ok=True)` passam a ser:

```python
    # One byte more than the limit is enough to know that it is too large.
    content = document.file.read(documents.LARGEST + 1)
    documents.save(folder, document.filename or "", content)
    return go_to(f"/orders/{order_id}")
```

E a última linha de `read_document`:

```python
    # `filename` makes it an attachment: the browser saves the file, and never opens it as a page of the portal.
    return FileResponse(path, media_type=documents.UNKNOWN, filename=path.name)
```

Alguns testes mais antigos enviam um texto, `note.txt`, e o portal agora está certo em recusar. Em `tests/test_access.py`, `tests/test_browser.py` e `tests/test_security.py`, troque `note.txt` por `note.pdf`, `name.txt` por `name.pdf`, e `b"practice"` por `b"%PDF-1.7 practice"`. Em `tests/test_portal.py`, apague `test_a_document_stays_in_its_folder` e `test_a_name_never_leaves_the_folder_on_windows`, com os imports de `only_name` e `PureWindowsPath`. Eles descrevem uma função que não existe mais, e a próxima aula escreve um teste mais forte no lugar deles.

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py page-sent-as-a-document
```

## Resultados esperados

Antes da correção, quatro testes falham. Dois dos motivos:

```text
E       AssertionError: assert 200 == 415
E       assert None == 'attachment; filename="invoice.pdf"'
```

Depois dela, todos passam, e o verificador mostra:

```text
1 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

Clique de novo no antigo `page.html`. Ele ainda está lá, mas agora o navegador o salva. Os comandos deste módulo foram executados no Linux.

## Erros comuns

Recusar só `.html`: um desenho `.svg` também é uma página, e a lista de fins ruins nunca termina. Acreditar em `document.content_type`: o visitante o escreveu. Ler o arquivo inteiro e medir depois: a memória já foi usada. Olhar só os primeiros bytes: um arquivo pode começar como PDF e se chamar `invoice.html`.

## Segurança

Use só arquivos inofensivos na prática, como esta página. Não baixe um documento malicioso real "para testar": ele pode atacar o seu próprio computador quando você o abre.

## Atividade guiada

1. Escreva um teste para os limites: um documento com um byte a mais recebe 413, um nome repetido recebe 409, e um documento além do máximo também. Use `monkeypatch` para deixar os limites pequenos.
2. Um arquivo começa com `%PDF-`, chama-se `invoice.pdf` e contém algo que ataca um leitor de PDF antigo. Ele passa? Quem corre perigo, e o que você proporia à Nortefrio?
3. Os fornecedores pedem para enviar os preços em CSV. Um CSV não tem primeiros bytes próprios. Decida como o portal deve recebê-lo.

Compare com a [resposta](../answers/README.pt-BR.md#receber-arquivos).

## Resumo

Aceite uma lista curta de tipos, confira o conteúdo e o nome juntos e limite tamanho e quantidade. Depois envie todo documento como arquivo para salvar. As duas defesas não dependem uma da outra, e nenhuma diz que um arquivo é inofensivo.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Próxima: Caminhos que escapam](../paths-that-escape/README.pt-BR.md)

# Arquivos e requisições externas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

O que conferir em um arquivo, um caminho, um arquivo compactado, um endereço ou um aviso que veio de fora.

## File Type Check

Aceita um documento pelos primeiros bytes e pelo final do nome juntos, e ignora o tipo que o navegador enviou.

**Forma**

```python
KINDS = {"type to answer": (b"first bytes", (".end", ".other-end"))}
```

**Exemplo**

```python
def kind_of(content: bytes, name: str) -> str | None:
    """The content decides. The type that the browser sent is not even read, because the visitor writes it."""
    for kind, (start, ends) in KINDS.items():
        if content.startswith(start) and name.lower().endswith(ends):
            return kind
    return None
```

**Cuidado:** Um arquivo que começa certo ainda pode prejudicar o programa que o abre. Esta conferência não substitui um antivírus nem uma conversão.

**Aprenda:** [Receber arquivos](../../modules/m07/receiving-files/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)

## Content-Disposition: attachment

Pede ao navegador para salvar um documento e não o abrir como uma página da sua origem.

**Forma**

```http
Content-Disposition: attachment; filename="name.pdf"
```

**Exemplo**

```python
# `filename` makes it an attachment: the browser saves the file, and never opens it as a page of the portal.
return FileResponse(path, media_type=kind, filename=name)
```

**Cuidado:** Envie também `X-Content-Type-Options: nosniff`. Não escreva este cabeçalho juntando textos com um nome de um visitante: deixe o framework fazer isso.

**Aprenda:** [Receber arquivos](../../modules/m07/receiving-files/README.pt-BR.md) · [Documentação](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Disposition)

## Path Containment

Confere se um caminho montado com um texto de fora continua dentro da pasta dele, depois de resolver `..`, links e caminhos completos.

**Forma**

```python
path = (folder / name).resolve()
if not path.is_relative_to(folder.resolve()):
    raise ValueError("outside the folder")
```

**Exemplo**

```python
identifier = secrets.token_hex(16)
db.execute("INSERT INTO documents (id, order_id, name, kind) VALUES (?, ?, ?, ?)",
           (identifier, order_id, name, kind))
(folder / "documents" / identifier).write_bytes(content)
```

**Cuidado:** Tirar `..` do texto não basta, e `is_relative_to` sem `resolve` só compara textos. O exemplo é mais forte: o nome do visitante nunca vira um caminho.

**Aprenda:** [Caminhos que escapam](../../modules/m07/paths-that-escape/README.pt-BR.md) · [Documentação](https://docs.python.org/3/library/pathlib.html)

## ZIP Inspection

Olha a quantidade, o tamanho e os caminhos dos arquivos em um arquivo compactado antes de extrair qualquer um deles.

**Forma**

```python
with zipfile.ZipFile(path) as archive:
    entries = archive.infolist()
```

**Exemplo**

```python
if len(entries) > MOST or sum(entry.file_size for entry in entries) > LARGEST:
    raise ValueError("too many files, or too large")
with archive.open(entries[0]) as file:
    content = file.read(LARGEST + 1)  # count the real bytes too
```

**Cuidado:** `file_size` é o que o arquivo diz de si mesmo, então limite também os bytes que você realmente lê. Se o seu serviço não precisa de arquivos compactados, recuse-os, como o Stockgate faz.

**Aprenda:** [Arquivos compactados](../../modules/m07/archives-and-their-contents/README.pt-BR.md) · [Documentação](https://docs.python.org/3/library/zipfile.html)

## SSRF Allowlist

Chama só as origens que estão nas configurações. Sem isso, um visitante faz o seu servidor chamar endereços dentro da sua rede.

**Forma**

```text
scheme, host and port, compared whole with a list; no redirect; a limit of time and size
```

**Exemplo**

```python
if origin not in carriers():
    raise Refused("This is not the address of a known carrier")
```

**Cuidado:** Uma lista de endereços ruins falha: a mesma máquina tem muitos nomes e números. Um redirecionamento de um endereço bom pode levar para dentro, então não o siga.

**Aprenda:** [Um cliente externo seguro](../../modules/m07/a-safe-outgoing-client/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)

## Resolved Address Check

Confere o número por trás de um nome e se conecta a esse mesmo número, porque quem é dono do nome pode mudar para onde ele leva.

**Forma**

```python
ip_address(number).is_global
```

**Exemplo**

```python
found = [str(entry[4][0]) for entry in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)]
if not found or not all(ip_address(number).is_global for number in found):
    raise Refused("The carrier has an address that the portal does not call")
```

**Cuidado:** Conferir o nome e depois dar o nome ao cliente pergunta duas vezes, e a segunda resposta pode ser outra. Conecte ao número conferido, e mantenha o nome para o certificado.

**Aprenda:** [Um cliente externo seguro](../../modules/m07/a-safe-outgoing-client/README.pt-BR.md) · [Documentação](https://docs.python.org/3/library/ipaddress.html)

## Webhook Signature

Prova que um aviso veio do parceiro: um HMAC do identificador, do horário e dos bytes exatos do corpo.

**Forma**

```http
webhook-id: identifier of the notice
webhook-timestamp: seconds since 1970
webhook-signature: v1,base64 of the HMAC
```

**Exemplo**

```python
def sign(key: str, notice: str, moment: str, body: bytes) -> str:
    text = f"{notice}.{moment}.".encode() + body
    return "v1," + base64.b64encode(hmac.digest(key.encode(), text, "sha256")).decode()
```

**Cuidado:** Confira antes de interpretar o corpo. Recuse um horário antigo e um identificador que você já viu, ou uma cópia de um aviso bom funciona de novo. Ela prova quem enviou, e não que o conteúdo está certo.

**Aprenda:** [Webhooks assinados](../../modules/m07/signed-webhooks/README.pt-BR.md) · [Documentação](https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md)

## Concurrency Limit

Dá poucos lugares para o trabalho caro, para algumas requisições não conseguirem parar o serviço para todos. Quem não acha lugar recebe 503.

**Forma**

```http
HTTP/1.1 503 Service Unavailable
Retry-After: 5
```

**Exemplo**

```python
# Each password costs 16 MB of memory and a processor. Each call to a carrier can hold a thread for seconds.
PASSWORDS = Turns(places=4, seconds=5)
OUTGOING = Turns(places=4, seconds=1)
```

**Cuidado:** Meça primeiro qual requisição custa mais. Um limite no programa não barra uma enxurrada de requisições: isso pede outro na frente dele. Limite também o tamanho do corpo.

**Aprenda:** [Limites para o trabalho caro](../../modules/m07/limits-on-expensive-work/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Denial_of_Service_Cheat_Sheet.html)

---

[Guia](../../docs/localized/README.pt-BR.md) · [Referência](../README.pt-BR.md) · [Anterior: Escolhas de criptografia](../cryptography-choices/README.pt-BR.md) · [Próxima: Dependências e ferramentas](../dependencies-and-tools/README.pt-BR.md)

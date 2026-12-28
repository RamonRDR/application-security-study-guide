# Escolhas de criptografia

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Que ferramenta responde a cada pergunta, de um hash a um certificado, e como guardar e trocar a chave dela.

## Cryptographic Hash

Responde "é o mesmo conteúdo?" com uma impressão digital curta que qualquer pessoa consegue calcular. SHA-256 é uma escolha comum.

**Forma**

```python
hashlib.sha256(content).hexdigest()
```

**Exemplo**

```python
def fingerprint(message):
    """A hash. Anyone can calculate it."""
    return hashlib.sha256(message).hexdigest()
```

**Cuidado:** Ele não diz quem fez o conteúdo. Um atacante que muda a mensagem calcula o hash de novo. Também é rápido demais para senhas.

**Aprenda:** [Hash, assinatura ou cifra](../../modules/m06/choosing-the-right-tool/README.pt-BR.md) · [Documentação](https://csrc.nist.gov/pubs/fips/180-4/upd1/final)

## HMAC

Responde "isto veio de alguém que tem a nossa chave, sem mudança?". Os dois lados têm a mesma chave.

**Forma**

```python
hmac.digest(key, message, "sha256")
```

**Exemplo**

```python
def seal(message, key):
    """An HMAC. Only who has the key can calculate it."""
    return hmac.digest(key, message, "sha256").hex()
```

**Cuidado:** Não junte a chave e a mensagem em um hash comum. E quem consegue conferir um HMAC também consegue fazer um, então ele não prova qual dos lados o fez.

**Aprenda:** [Hash, assinatura ou cifra](../../modules/m06/choosing-the-right-tool/README.pt-BR.md) · [Documentação](https://docs.python.org/3/library/hmac.html)

## Digital Signature

Responde "quem fez isto?" para pessoas que não podem conseguir fazê-lo. A chave privada assina, e a chave pública confere.

**Forma**

```text
private key, only with the author: sign(message)
public key, with everyone:         verify(signature, message)
```

**Exemplo**

```python
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

private_key = Ed25519PrivateKey.generate()
signature = private_key.sign(b"Paper boxes: 12000")
private_key.public_key().verify(signature, b"Paper boxes: 12000")  # raises InvalidSignature when it is wrong
```

**Cuidado:** A chave pública precisa chegar por um caminho em que você confia, ou você confere a assinatura do atacante. O Python sozinho não assina: o pacote `cryptography`, que o Stockgate não usa, assina.

**Aprenda:** [Hash, assinatura ou cifra](../../modules/m06/choosing-the-right-tool/README.pt-BR.md) · [Documentação](https://cryptography.io/en/latest/hazmat/primitives/asymmetric/ed25519/)

## Fernet

Criptografa um texto com uma chave, para só quem tem a chave o ler, e percebe quando alguém o mudou. Faz parte do pacote `cryptography`.

**Forma**

```python
token = Fernet(key).encrypt(content)
content = Fernet(key).decrypt(token)
```

**Exemplo**

```python
from cryptography.fernet import Fernet

key = Fernet.generate_key()  # it lives outside the database that has the token
token = Fernet(key).encrypt(b"account of Serra Azul")
assert Fernet(key).decrypt(token) == b"account of Serra Azul"
```

**Cuidado:** Uma chave ao lado dos dados não protege nada: quem copia um copia os dois. Se a chave se perde, ninguém abre os dados de novo. Não criptografe senhas: use um hash lento.

**Aprenda:** [Hash, assinatura ou cifra](../../modules/m06/choosing-the-right-tool/README.pt-BR.md) · [Documentação](https://cryptography.io/en/latest/fernet/)

## secrets Module

Cria valores aleatórios que ninguém consegue prever, para uma sessão, um código ou uma chave.

**Forma**

```python
secrets.token_urlsafe(32)
secrets.token_hex(16)
secrets.choice(options)
```

**Exemplo**

```python
code = secrets.token_urlsafe(32)
```

**Cuidado:** Não use `random`, o relógio ou um UUID para abrir uma porta. Conte quantos valores eram possíveis, e não olhe se o texto parece estranho.

**Aprenda:** [Números que ninguém adivinha](../../modules/m06/numbers-nobody-can-guess/README.pt-BR.md) · [Documentação](https://docs.python.org/3/library/secrets.html)

## hmac.compare_digest

Compara dois segredos sem parar na primeira letra diferente, para o tempo não dizer quanto de uma tentativa estava certo.

**Forma**

```python
hmac.compare_digest(sent_bytes, expected_bytes)
```

**Exemplo**

```python
def is_one_of(sent: str, accepted: list[str]) -> bool:
    """Without a configured key, the answer is always no. The comparison looks at every key until its end."""
    digest = hashlib.sha256(sent.encode()).digest()
    return any([hmac.compare_digest(digest, hashlib.sha256(key.encode()).digest()) for key in accepted])
```

**Cuidado:** Com textos, ele aceita só ASCII, e uma letra como `ñ` enviada por um visitante causa um erro. Transforme os dois lados em bytes antes.

**Aprenda:** [Trocar uma chave em uso](../../modules/m06/changing-a-key-in-use/README.pt-BR.md) · [Documentação](https://docs.python.org/3/library/hmac.html)

## ssl.create_default_context

Prepara um cliente que confere quem assinou o certificado do outro lado, as datas e o nome dele, antes de enviar qualquer coisa.

**Forma**

```python
context = ssl.create_default_context()
context.load_verify_locations("authority-of-the-company.pem")
```

**Exemplo**

```python
connection.sock = ssl.create_default_context().wrap_socket(plain, server_hostname=host)
```

**Cuidado:** `verify=False` e `CERT_NONE` mantêm a criptografia e aceitam qualquer um, inclusive um atacante no meio. Quando um servidor bom é recusado, acrescente a autoridade dele a esse cliente.

**Aprenda:** [Conferir o outro lado](../../modules/m06/checking-the-other-side/README.pt-BR.md) · [Documentação](https://docs.python.org/3/library/ssl.html)

## Secret Outside the Code

Lê uma chave das configurações da máquina, para uma cópia do código não abrir nada e a chave poder mudar sem uma versão nova.

**Forma**

```python
key = os.environ.get("NAME_OF_THE_SETTING", "")
```

**Exemplo**

```python
found = [key.strip() for key in os.environ.get(name, "").split(",") if key.strip()]
if any(len(key) < SHORTEST_KEY for key in found):
    # The message has the name of the variable, and never its value.
    raise RuntimeError(f"Each key of {name} needs at least {SHORTEST_KEY} characters")
```

**Cuidado:** Sem a configuração, recuse todo mundo: uma chave padrão é de novo uma chave no código. Uma variável ainda pode ser lida por outros programas da mesma pessoa, então um serviço de verdade costuma usar um serviço de segredos.

**Aprenda:** [Trocar uma chave em uso](../../modules/m06/changing-a-key-in-use/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

## Key Rotation

Troca uma chave sem recusar uma requisição válida: o lado que confere aceita duas chaves enquanto o outro lado muda.

**Forma**

```text
1. the side that checks accepts the old and the new
2. the side that sends changes to the new
3. the side that checks forgets the old
```

**Exemplo**

```text
STOCKGATE_FEED_KEYS = old key,new key    while the accounting system changes
STOCKGATE_FEED_KEYS = new key            the end of the change
```

**Cuidado:** A troca só termina quando a chave antiga deixa de funcionar. Se um estranho a tem, retire-a na hora e aceite que algumas requisições válidas sejam recusadas.

**Aprenda:** [Trocar uma chave em uso](../../modules/m06/changing-a-key-in-use/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Key_Management_Cheat_Sheet.html)

---

[Guia](../../docs/localized/README.pt-BR.md) · [Referência](../README.pt-BR.md) · [Anterior: Cabeçalhos de segurança](../security-headers/README.pt-BR.md) · [Próxima: Arquivos e requisições externas](../files-and-outgoing-requests/README.pt-BR.md)

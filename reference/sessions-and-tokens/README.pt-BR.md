# Sessões e tokens

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

O que o navegador carrega depois do login, como cada atributo do cookie o protege e como ele deixa de funcionar.

## Session Identifier

Um texto aleatório que diz quem está pedindo. Para o servidor, quem o tem é aquela pessoa, então ninguém pode adivinhá-lo.

**Forma**

```python
token = secrets.token_urlsafe(32)
```

**Exemplo**

```python
token = secrets.token_urlsafe(32)
db.execute("INSERT INTO sessions (id, person, started, seen) VALUES (?, ?, ?, ?)",
           (hash_token(token), person, clock.now(), clock.now()))
```

**Cuidado:** Não o monte com o nome, um contador ou o relógio, nem atrás de um hash. Nunca o ponha em um endereço: endereços ficam em logs e no histórico.

**Aprenda:** [Identificadores de sessão](../../modules/m03/session-identifiers/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

## Session Token Hash

Guarda só o hash do identificador, para uma cópia do banco não abrir nenhuma sessão.

**Forma**

```text
browser: the token          database: sha256(token)
```

**Exemplo**

```python
def hash_token(token: str) -> str:
    """A fast hash is enough here, because nobody can guess 256 random bits. Passwords are different."""
    return hashlib.sha256(token.encode()).hexdigest()
```

**Cuidado:** Um hash rápido serve só para um valor aleatório longo. Não copie esta função para senhas.

**Aprenda:** [Identificadores de sessão](../../modules/m03/session-identifiers/README.pt-BR.md) · [Documentação](https://docs.python.org/3/library/secrets.html)

## Session Renewal at Login

Cria um identificador novo a cada login e encerra o antigo. Isso barra a fixação de sessão, em que um atacante planta um identificador conhecido e espera.

**Forma**

```text
login accepted: end the old session, create another identifier, send the new cookie
```

**Exemplo**

```python
def start(db: sqlite3.Connection, request: Request, response: Response, person: int) -> None:
    """Every login has a new identifier, and the old one of this browser stops working."""
    end(db, request)
    token = secrets.token_urlsafe(32)
```

**Cuidado:** Nunca aceite um identificador que o servidor não criou. Se o seu sistema tem visitantes com sessão, renove-a quando eles fazem login.

**Aprenda:** [Identificadores de sessão](../../modules/m03/session-identifiers/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

## HttpOnly

Diz ao navegador para não mostrar o cookie aos scripts, para um script na página não conseguir copiá-lo e levá-lo embora.

**Forma**

```http
Set-Cookie: name=value; HttpOnly
```

**Exemplo**

```python
response.set_cookie(COOKIE, token, httponly=True, samesite="lax", secure=os.environ.get("STOCKGATE_HTTPS") == "1")
```

**Cuidado:** Ele não impede XSS. O script continua na página e faz requisições, e o navegador inclui o cookie nelas.

**Aprenda:** [Proteger o cookie de sessão](../../modules/m03/protecting-the-session-cookie/README.pt-BR.md) · [Documentação](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)

## Secure

Envia o cookie só por HTTPS, para alguém na rede não o ler.

**Forma**

```http
Set-Cookie: name=value; Secure
```

**Exemplo**

```python
# Over HTTPS, set STOCKGATE_HTTPS=1 and the browser never sends the cookie without encryption.
secure = os.environ.get("STOCKGATE_HTTPS") == "1"
```

**Cuidado:** Em um endereço `http` comum, o navegador recusa o cookie, e o login parece não funcionar. Corrija o endereço, e não tire o atributo.

**Aprenda:** [Proteger o cookie de sessão](../../modules/m03/protecting-the-session-cookie/README.pt-BR.md) · [Documentação](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)

## SameSite

Decide se o cookie viaja em requisições que começam em outro site. Com `Lax`, um link o leva e um formulário enviado por POST não.

**Forma**

```http
Set-Cookie: name=value; SameSite=Strict
Set-Cookie: name=value; SameSite=Lax
Set-Cookie: name=value; SameSite=None; Secure
```

**Exemplo**

```http
Set-Cookie: stockgate_session=...; HttpOnly; Path=/; SameSite=lax
```

**Cuidado:** Um site é mais amplo que uma origem: outro subdomínio é o mesmo site. Use-o junto com uma conferência do formulário, e nunca mude dados com GET.

**Aprenda:** [Proteger o cookie de sessão](../../modules/m03/protecting-the-session-cookie/README.pt-BR.md) · [Documentação](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)

## Session Expiration

Encerra uma sessão depois de um tempo sem uso e depois de um tempo total, para uma esquecida ou roubada não viver para sempre.

**Forma**

```text
valid = seen less than IDLE ago, and started less than LONGEST ago
```

**Exemplo**

```python
IDLE = 30 * 60
LONGEST = 8 * 60 * 60
```

**Cuidado:** O tempo conta no servidor. Um vencimento só no cookie é um pedido ao navegador, e uma cópia do cookie não obedece.

**Aprenda:** [Encerrar uma sessão](../../modules/m03/ending-a-session/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

## Session Revocation

Apaga a sessão no servidor no logout, e todas as sessões de uma pessoa quando a senha muda.

**Forma**

```sql
DELETE FROM sessions WHERE id = :hash_of_the_token;
DELETE FROM sessions WHERE person = :person;
```

**Exemplo**

```python
def end_all(db: sqlite3.Connection, person: int) -> None:
    db.execute("DELETE FROM sessions WHERE person = ?", (person,))
```

**Cuidado:** Apagar só o cookie deixa a sessão aberta para quem tem uma cópia. Prove o logout com o cookie antigo, e não com o navegador.

**Aprenda:** [Encerrar uma sessão](../../modules/m03/ending-a-session/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

## JWT Validation

Confere se um token assinado usa o algoritmo esperado, tem a assinatura certa, vem do emissor certo, é para este serviço e não venceu.

**Forma**

```text
algorithm fixed in the code, then the signature, then iss, aud and exp
```

**Exemplo**

```python
if claims["iss"] != ISSUER or claims["aud"] != AUDIENCE:
    raise BadToken("not from the portal or not for this service")
if claims["exp"] <= now:
    raise BadToken("expired")
```

**Cuidado:** Nunca tire o algoritmo do token. Em código de verdade, use uma biblioteca mantida e diga a ela os algoritmos, a audiência e o emissor. Um token vale até vencer, mesmo depois de um logout.

**Aprenda:** [Erros comuns com JWT](../../modules/m03/mistakes-with-jwt/README.pt-BR.md) · [Documentação](https://datatracker.ietf.org/doc/html/rfc8725)

---

[Guia](../../docs/localized/README.pt-BR.md) · [Referência](../README.pt-BR.md) · [Anterior: Senhas e login](../passwords-and-login/README.pt-BR.md) · [Próxima: Padrões de controle de acesso](../access-control-patterns/README.pt-BR.md)

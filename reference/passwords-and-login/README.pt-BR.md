# Senhas e login

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Como guardar uma senha, frear tentativas, recuperar uma conta e pedir um segundo fator.

## hashlib.scrypt

Calcula um hash de senha lento e que gasta memória de propósito, para cada tentativa em um banco roubado custar tempo.

**Forma**

```python
hashlib.scrypt(password, salt=salt, n=cost, r=blocks, p=times, maxmem=limit, dklen=length)
```

**Exemplo**

```python
# 2**COST rounds of 8 blocks, 5 times: 16 MB of memory and some tenths of a second for each try.
COST, BLOCKS, TIMES = 14, 8, 5


def scrypt(text: str, salt: str, cost: int, blocks: int, times: int) -> str:
    return hashlib.scrypt(text.encode(), salt=bytes.fromhex(salt), n=2**cost, r=blocks, p=times,
                          maxmem=256 * blocks * 2**cost, dklen=32).hex()
```

**Cuidado:** Use um sal aleatório novo para cada senha, e guarde os números junto com o hash. SHA-256 sozinho é rápido, então é errado aqui mesmo com um sal.

**Aprenda:** [Atualizar senhas guardadas](../../modules/m06/upgrading-stored-passwords/README.pt-BR.md) · [Documentação](https://docs.python.org/3/library/hashlib.html)

## Password Hash Upgrade

Passa hashes rápidos antigos para um lento sem pedir senhas novas: envolva todos hoje, e guarde a forma direta no próximo login.

**Forma**

```text
today:            slow_hash(old_hash), for everyone
at the next login: slow_hash(password), for the person who entered
```

**Exemplo**

```python
if is_old(person["password"]):
    # Only now the portal knows the password, so this is the moment to store it in the new way.
    db.execute("UPDATE people SET password = ? WHERE id = ?", (hash_password(password), person["id"]))
```

**Cuidado:** Envolva todos em uma só transação. Se a atualização para no meio e roda de novo, alguns hashes são envolvidos duas vezes e a senha certa é recusada.

**Aprenda:** [Atualizar senhas guardadas](../../modules/m06/upgrading-stored-passwords/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)

## Password Length Rule

Pede tamanho e não símbolos, porque uma frase longa é mais fácil de lembrar e mais difícil de adivinhar.

**Forma**

```text
at least 15 characters when the password is the only factor
accept at least 64, with spaces
no rule about symbols, and no change without a reason
```

**Exemplo**

```python
SHORTEST, LONGEST = 15, 128
if len(password) < SHORTEST:
    problem = f"The password needs at least {SHORTEST} characters. A sentence works well"
```

**Cuidado:** Aplique a regra quando uma senha é criada ou trocada. No login, aceite as antigas, ou quem tem uma senha curta fica de fora.

**Aprenda:** [Senhas que as pessoas conseguem usar](../../modules/m03/passwords-people-can-use/README.pt-BR.md) · [Documentação](https://pages.nist.gov/800-63-4/sp800-63b.html)

## Common Password Blocklist

Recusa as senhas que os atacantes tentam primeiro, porque só o tamanho aceita `passwordpassword`.

**Forma**

```python
if password.casefold() in COMMON:
    problem = "a sentence that says why, so that the person can choose another"
```

**Exemplo**

```python
simple = password.casefold()
if simple in COMMON or len(set(simple)) < 4:
    problem = "This password is one of the first that an attacker tries"
```

**Cuidado:** Compare a senha inteira, e não partes dela. A lista do Stockgate é uma amostra pequena: um serviço de verdade usa uma lista de senhas vazadas.

**Aprenda:** [Senhas que as pessoas conseguem usar](../../modules/m03/passwords-people-can-use/README.pt-BR.md) · [Documentação](https://pages.nist.gov/800-63-4/sp800-63b.html)

## Login Attempt Limit

Conta as tentativas por nome e endereço, e responde 429 com o tempo de espera quando foram muitas.

**Forma**

```http
HTTP/1.1 429 Too Many Requests
Retry-After: seconds
```

**Exemplo**

```python
if total > TRIES:
    db.rollback()
    wait = first + WINDOW - clock.now()
    raise HTTPException(429, "Too many tries. Wait and try again", {"Retry-After": str(wait)})
```

**Cuidado:** Conte antes de conferir a senha, ou muitas requisições ao mesmo tempo passam juntas. Uma contagem só por nome deixa um estranho trancar quem é dono da conta, e esta não barra muitas máquinas.

**Aprenda:** [Limitar tentativas de senha](../../modules/m03/limiting-password-guesses/README.pt-BR.md) · [Documentação](https://datatracker.ietf.org/doc/html/rfc6585)

## Same Answer for Every Login Mistake

Esconde quais nomes existem, no texto da resposta e no tempo que ela leva.

**Forma**

```text
wrong name, wrong password or wrong code: the same status, the same text and the same work
```

**Exemplo**

```python
def check_password(password: str, stored: str | None) -> bool:
    """Without a stored password the work is the same, so the time does not tell which names exist."""
    kind, cost, blocks, times, salt, expected = (stored or NOBODY).split("$")
    text = hashlib.sha256(password.encode()).hexdigest() if kind == "scrypt-of-sha256" else password
    same = hmac.compare_digest(scrypt(text, salt, int(cost), int(blocks), int(times)), expected)
    return same and stored is not None
```

**Cuidado:** A recuperação de senha e a página que cria uma conta podem contar o mesmo segredo. Dê a elas uma só resposta também.

**Aprenda:** [Um segundo fator](../../modules/m03/a-second-factor/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)

## Password Reset Code

Deixa uma pessoa entrar sem a senha antiga, então pede o cuidado de um login: aleatório, de vida curta e usado uma vez.

**Forma**

```python
code = secrets.token_urlsafe(32)
```

**Exemplo**

```python
# Deleting and reading in one command: two requests at the same time cannot use the same code.
found = db.execute("DELETE FROM reset_codes WHERE code = ? AND expires > ? RETURNING person",
                   (sessions.hash_token(code), clock.now())).fetchone()
```

**Cuidado:** Guarde só o hash do código. No fim, encerre todas as sessões da pessoa e envie uma mensagem sobre a troca.

**Aprenda:** [Recuperação de senha segura](../../modules/m03/safe-password-reset/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html)

## TOTP Code

Pede seis dígitos que mudam a cada 30 segundos, para uma senha roubada não bastar.

**Forma**

```text
code = six digits of HMAC(secret, time in seconds // 30)
```

**Exemplo**

```python
changed = db.execute("UPDATE people SET last_step = ? WHERE id = ? AND last_step < ?", (step, person, step))
```

**Cuidado:** Cada código funciona uma vez, e as tentativas têm limite. Ele não barra uma página falsa que envia o código na hora para a verdadeira.

**Aprenda:** [Um segundo fator](../../modules/m03/a-second-factor/README.pt-BR.md) · [Documentação](https://datatracker.ietf.org/doc/html/rfc6238)

---

[Guia](../../docs/localized/README.pt-BR.md) · [Referência](../README.pt-BR.md) · [Anterior: Defesas contra injeção](../injection-defenses/README.pt-BR.md) · [Próxima: Sessões e tokens](../sessions-and-tokens/README.pt-BR.md)

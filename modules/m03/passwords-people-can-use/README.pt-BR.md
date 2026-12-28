# Senhas que as pessoas conseguem usar

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Escrever uma regra de senha baseada em tamanho e vazamentos conhecidos, não em símbolos

## Pré-requisitos

[Limitar tentativas de senha](../limiting-password-guesses/README.pt-BR.md).

## Conceitos

"No mínimo 8 caracteres, com letra maiúscula, número e símbolo, trocada a cada 90 dias." Quase todo mundo responde a essa regra do mesmo jeito: `Password1!` e, três meses depois, `Password2!`. A regra foi cumprida, e o atacante conhece o truque. A pessoa se irrita e não ganha nada.

A recomendação atual do NIST, o instituto de padrões dos Estados Unidos, está na [SP 800-63B-4](https://pages.nist.gov/800-63-4/sp800-63b/authenticators). Para um serviço, os pontos principais são:

- No mínimo 15 caracteres quando a senha é a única prova, e no mínimo 8 quando sempre há um segundo fator.
- Nenhuma regra sobre maiúsculas, números ou símbolos.
- Nenhuma troca por calendário. Peça uma senha nova quando houver evidência de que ela foi exposta.
- Compare a senha nova inteira com uma lista de senhas comuns e vazadas.
- Aceite senhas longas, de 64 caracteres ou mais, e deixe os gerenciadores de senha preencherem o campo.

De onde vem a lista? O serviço Have I Been Pwned deixa um programa perguntar por uma senha vazada sem enviá-la. O programa calcula o SHA-1 da senha e envia só os 5 primeiros caracteres. A [resposta](https://haveibeenpwned.com/API/v3) traz o resto de cada hash conhecido que começa assim, e o programa procura o seu em casa. O serviço fica sabendo de um grupo de muitas senhas, e não de qual você perguntou. Essa ideia se chama k-anonimato.

O Stockgate não o chama, porque a prática não sai da sua máquina. Ele tem uma lista minúscula, só para mostrar o lugar da conferência.

## Exemplos

O único lugar em que a pessoa escolhe uma senha é a recuperação. Acrescente a prova a `tests/test_security.py`:

```python
def test_a_reset_refuses_a_short_password(visitor, log_in):
    ana = log_in("ana")
    visitor.post("/forgot", data={"name": "ana"})
    code = ana.get("/mail").text.split("Your reset code is ")[1].split("<")[0]
    assert visitor.post("/reset", data={"code": code, "password": "Ab1!"}).status_code == 422
    assert visitor.post("/reset", data={"code": code, "password": "blue pallets sing"}).status_code == 200
```

Crie `app/passwords.py`:

```python
"""The rule for a new password: long, and not one that everybody tries first."""
SHORTEST, LONGEST = 15, 128
# A small sample for the practice. A real service compares with a list of leaked passwords.
COMMON = {"passwordpassword", "password12345678", "123456789012345", "1234567890123456", "qwertyuiopasdfgh",
          "aaaaaaaaaaaaaaa", "letmeinletmein1", "iloveyouiloveyou"}


def problem_with(password: str, name: str) -> str | None:
    """Return what is wrong with the password, or None. It asks for no symbol, number or capital letter."""
    if len(password) < SHORTEST:
        return f"The password needs at least {SHORTEST} characters. A sentence works well"
    if len(password) > LONGEST:
        return f"The password has more than {LONGEST} characters"
    simple = password.casefold()
    if simple in COMMON or len(set(simple)) < 4:
        return "This password is one of the first that an attacker tries"
    if simple.replace(name.casefold(), "").replace("stockgate", "").strip(" -_.0123456789") == "":
        return "This password has only your name, the name of the portal and numbers"
    return None
```

Em `app/access.py`, importe a função e substitua `reset`:

```python
from app.passwords import problem_with


@router.post("/reset")
def reset(db: Database, code: Annotated[str, Form()], password: Annotated[str, Form()]) -> Response:
    found = db.execute("SELECT person FROM reset_codes WHERE code = ?", (code,)).fetchone()
    if found is None:
        raise HTTPException(400, "Unknown code")
    person = db.execute("SELECT * FROM people WHERE id = ?", (found["person"],)).fetchone()
    problem = problem_with(password, person["name"])
    if problem is not None:
        raise HTTPException(422, problem)
    db.execute("UPDATE people SET password = ? WHERE id = ?", (hash_password(password), person["id"]))
    db.execute("DELETE FROM reset_codes WHERE person = ?", (person["id"],))
    return go_to("/login")
```

Um teste antigo agora quebra por um bom motivo: `test_password_reset`, em `tests/test_portal.py`, usa `a new password`, com 14 caracteres. Troque por `a much longer password` nos dois lugares. A regra mudou, então o teste muda junto.

## Resultados esperados

Antes da correção, o portal aceita quatro caracteres, com maiúscula, número e símbolo:

```text
E       AssertionError: assert 200 == 422
```

Depois dela, todos os testes passam. Para ver a ideia dos 5 caracteres sem usar a rede, execute isto com uma senha que todo mundo conhece:

```bash
python -c "import hashlib; h = hashlib.sha1(b'password').hexdigest().upper(); print(h[:5], h[5:])"
```

```text
5BAA6 1E4C9B93F3F0682250B6CF8331B7EE68FD8
```

Um programa enviaria `5BAA6` e procuraria a segunda parte na resposta.

## Erros comuns

Acrescentar "só um símbolo" à regra: você voltou a `Password1!`. Recusar espaços: uma frase é fácil de lembrar, e tem espaços. Cortar uma senha longa sem avisar: a pessoa acredita em uma senha que não é a guardada. Ler o SHA-1 daqui como um jeito de guardar senhas: ele é só um índice para procurar em uma lista pública. O módulo M06 corrige como o portal as guarda.

## Segurança

Não teste as suas senhas reais com os comandos desta aula: o terminal guarda um histórico. E nunca escreva no log uma senha recusada, porque muitas vezes ela é a senha certa de outro site.

## Atividade guiada

1. Diga quais destas senhas o portal aceita para a Ana, e por quê: `Tr0ub4dor&3`, `a rainy day in may`, `Password12345678`, `abababababababab`, `ana-stockgate-2026`, `stockgate password`. Depois crie `try_passwords.py` em `my-stockgate` e confira:

```python
from app.passwords import problem_with

for password in ("Tr0ub4dor&3", "a rainy day in may", "Password12345678",
                 "abababababababab", "ana-stockgate-2026", "stockgate password"):
    print(password, "|", problem_with(password, "ana"))
```

2. Uma das aceitas é uma senha ruim. Qual? O que a pegaria em um serviço de verdade?
3. Reescreva esta política e dê o motivo de cada mudança: "De 8 a 16 caracteres, com um símbolo. Troque a cada 90 dias. Para a sua segurança, é proibido colar."

Compare com a [resposta](../answers/README.pt-BR.md#senhas-que-as-pessoas-conseguem-usar).

## Resumo

Peça tamanho, recuse as senhas que os atacantes já conhecem e deixe o resto com a pessoa. Não exija símbolos e não force uma troca sem motivo. Uma regra que as pessoas conseguem seguir faz parte da defesa.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Limitar tentativas de senha](../limiting-password-guesses/README.pt-BR.md) · [Próxima: Identificadores de sessão](../session-identifiers/README.pt-BR.md)

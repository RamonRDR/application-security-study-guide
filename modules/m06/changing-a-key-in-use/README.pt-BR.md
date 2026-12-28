# Trocar uma chave em uso

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Trocar uma chave em passos, sem recusar nenhuma requisição válida

## Pré-requisitos

[Conferir o outro lado](../checking-the-other-side/README.pt-BR.md). Você volta para a pasta `my-stockgate`.

## Conceitos

O sistema de contabilidade lê `/feed/orders` com uma chave, e essa chave é uma linha de `app/partners.py`. Todos que já leram o código a têm, e ela também está em cada cópia, inclusive nos backups. E ela não muda sem uma versão nova do portal, então ninguém a troca.

A primeira metade da correção é tirar a chave do código. O portal a lê de uma variável da máquina, e sem chave não há feed. Uma chave padrão "para facilitar" seria a mesma falha de novo.

A segunda metade é conseguir trocá-la. O portal e o sistema de contabilidade não são atualizados no mesmo segundo. Se um muda primeiro, requisições válidas são recusadas até o outro acompanhar. Então o portal aceita duas chaves por alguns dias:

| Etapa | O portal aceita | O parceiro envia |
|---|---|---|
| 1. Antes | Antiga | Antiga |
| 2. O portal conhece a nova | Antiga e nova | Antiga |
| 3. O parceiro troca, em qualquer dia | Antiga e nova | Nova |
| 4. O portal esquece a antiga | Nova | Nova |

A troca só termina na etapa 4. Essa ordem é para uma troca planejada. Quando um estranho tem a chave antiga, tire-a na hora e aceite que algumas requisições válidas sejam recusadas. É o caso de `practice-feed-key`, que estava no código.

## Exemplos

A prova, em `tests/test_security.py`:

```python
def test_the_key_of_the_code_opens_nothing(visitor):
    assert visitor.get("/feed/orders", headers={"X-Feed-Key": "practice-feed-key"}).status_code == 401


def test_two_keys_while_one_takes_the_place_of_the_other(visitor, monkeypatch):
    old, new = "o" * 32, "n" * 32

    def answers(accepted):
        monkeypatch.setenv("STOCKGATE_FEED_KEYS", accepted)
        return [visitor.get("/feed/orders", headers={"X-Feed-Key": key}).status_code for key in (old, new)]

    assert answers(old) == [200, 401]
    assert answers(f"{old}, {new}") == [200, 200]
    assert answers(new) == [401, 200]
    assert answers("") == [401, 401]
```

Acrescente isto a `app/settings.py`, com os dois imports no início:

```python
import hashlib
import hmac

FEED_KEYS = "STOCKGATE_FEED_KEYS"
SHORTEST_KEY = 32


def keys(name: str) -> list[str]:
    """The keys of one variable, separated by commas. There are two only while one takes the place of the other."""
    found = [key.strip() for key in os.environ.get(name, "").split(",") if key.strip()]
    if any(len(key) < SHORTEST_KEY for key in found):
        # The message has the name of the variable, and never its value.
        raise RuntimeError(f"Each key of {name} needs at least {SHORTEST_KEY} characters")
    return found


def is_one_of(sent: str, accepted: list[str]) -> bool:
    """Without a configured key, the answer is always no. The comparison looks at every key until its end."""
    digest = hashlib.sha256(sent.encode()).digest()
    return any([hmac.compare_digest(digest, hashlib.sha256(key.encode()).digest()) for key in accepted])
```

Um `==` comum pode parar na primeira letra diferente, e o tempo diz quanto de uma tentativa estava certo. O `hmac.compare_digest` foi feito para não dizer. Em `app/partners.py`, apague o comentário da falha e a linha `FEED_KEY`, e mude o começo de `feed`:

```python
from app.settings import FEED_KEYS, is_one_of, keys


@router.get("/feed/orders")
def feed(db: Database, x_feed_key: Annotated[str, Header()] = "") -> list[dict[str, str | int]]:
    """The accounting system of the company reads every order here."""
    if not is_one_of(x_feed_key, keys(FEED_KEYS)):
        raise HTTPException(401, "Wrong key")
    return [dict(row) for row in every_order(db)]
```

Em `app/main.py`, uma configuração ruim para o portal no início, e não na primeira requisição. Mude o import e ponha a segunda parte depois de `prepare(app.state.folder)`:

```python
from app.settings import FEED_KEYS, data_folder, keys
```

```python
    # A wrong setting stops the portal at the start, and not at the first request.
    keys(FEED_KEYS)
```

Os testes precisam de uma chave que ninguém copiou. Em `tests/conftest.py`, acrescente o import, a chave e a fixture `feed_key`:

```python
import secrets

# Made for each run of the tests, so there is no key to copy.
FEED_KEY = secrets.token_urlsafe(32)


@pytest.fixture
def feed_key() -> str:
    return FEED_KEY
```

Na fixture `portal`, abaixo do outro `setenv`:

```python
    monkeypatch.setenv("STOCKGATE_FEED_KEYS", FEED_KEY)
```

Os testes mais antigos que enviam `practice-feed-key` e esperam os pedidos agora falham, por um bom motivo. Um é `test_the_feed_needs_its_key`, em `tests/test_portal.py`, e você pode ter outro do M04. Em cada um, acrescente o parâmetro `feed_key` à função e envie `{"X-Feed-Key": feed_key}`.

Para usar o feed, crie uma chave e inicie o portal no mesmo terminal. A chave não aparece no histórico dos comandos. No Bash:

```bash
export STOCKGATE_FEED_KEYS="$(python -c "import secrets; print(secrets.token_urlsafe(32))")"
python -m app
```

No PowerShell:

```powershell
$env:STOCKGATE_FEED_KEYS = python -c "import secrets; print(secrets.token_urlsafe(32))"
python -m app
```

## Resultados esperados

Antes da correção, a chave do código abre o feed:

```text
E       AssertionError: assert 200 == 401
```

Depois dela, os testes passam, e o verificador não encontra problema em `key-in-the-code`. Com uma chave curta demais, como `short-key`, o portal não inicia. A última linha do erro, sem o valor:

```text
RuntimeError: Each key of STOCKGATE_FEED_KEYS needs at least 32 characters
```

Os comandos foram executados no Bash. O do PowerShell não foi executado aqui.

## Erros comuns

Pôr a chave em um arquivo `settings.json` e fazer commit dele: ela saiu de um arquivo do código e entrou em outro. Aceitar qualquer chave quando a variável está vazia: uma configuração esquecida abre todos os pedidos. Iniciar o portal em outro terminal: a variável pertence ao terminal em que você a escreveu. Parar na etapa 3 porque "tudo funciona": a chave antiga abre a porta por anos.

## Segurança

Uma variável é melhor que o código, e não é um cofre. Programas iniciados pela mesma pessoa conseguem lê-la, e uma página de erro que lista as configurações a mostra. Serviços reais costumam usar um serviço de segredos, que também registra quem leu cada um. Nunca envie uma chave por chat ou por e-mail.

## Atividade guiada

1. Um colega escreveu este plano: "Segunda, o portal troca para a chave nova. Terça, o sistema de contabilidade troca. Sexta, apagamos a chave antiga das nossas anotações." Quais requisições são recusadas, e quando? Reescreva o plano.
2. Antes da etapa 4, como você sabe que ninguém usa a chave antiga? Decida que a antiga é sempre a primeira da lista e faça o portal escrever um aviso no log quando ela é usada enquanto há duas. O log não pode ter a chave. Escreva o teste primeiro, com `caplog`.
3. Passa uma semana sem nenhum aviso. É seguro tirar a chave antiga? Cite um caso em que não é.

Compare com a [resposta](../answers/README.pt-BR.md#trocar-uma-chave-em-uso).

## Resumo

Guarde chaves fora do código, recuse tudo quando não há nenhuma e aceite duas enquanto uma troca acontece. Primeiro o lado que confere conhece a chave nova, depois o lado que envia troca, e no fim a antiga para de funcionar. Se a antiga vazou, pule a espera.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Conferir o outro lado](../checking-the-other-side/README.pt-BR.md) · [Próxima: Um segredo no histórico](../a-secret-in-the-history/README.pt-BR.md)

# Webhooks assinados

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Aceitar um aviso só quando ele é assinado, recente e novo

## Pré-requisitos

[Um cliente externo seguro](../a-safe-outgoing-client/README.pt-BR.md). Opcional: [webhooks](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m06/webhooks/README.pt-BR.md) no guia de HTTP.

## Conceitos

Esta foi a primeira ameaça do seu modelo no M01. Qualquer um que conheça o endereço `/webhooks/deliveries` envia `{"order": 1, "status": "delivered"}`, e um pedido que nunca saiu parece entregue. A transportadora é um programa. Ela não tem sessão, e o endereço dela na rede pode mudar. Então cada aviso precisa levar a própria prova.

Os dois lados compartilham uma chave, e a transportadora envia um HMAC, como você escolheu no M06. Usamos os cabeçalhos do [Standard Webhooks](https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md), para ninguém inventar um formato: `webhook-id`, `webhook-timestamp` e `webhook-signature`. O portal faz três perguntas:

- **É assinado?** O HMAC cobre o identificador, a hora e o corpo, unidos com pontos. Ele cobre os bytes exatos do corpo, então calculamos antes que qualquer parser toque neles.
- **É recente?** Uma assinatura vale para sempre. A hora não: aceitamos cinco minutos de diferença.
- **É novo?** Dentro desses cinco minutos, uma cópia ainda serve. Então o portal anota cada identificador e faz o trabalho só uma vez.

O identificador e a mudança do pedido são salvos na mesma transação. Se a mudança é recusada, o identificador não é gasto, e a transportadora pode tentar de novo depois. Um aviso repetido recebe 200, porque um erro faria a transportadora enviá-lo de novo.

A assinatura prova quem enviou o aviso. Não prova que a caixa chegou. As regras do M04 sobre os estados ainda rodam depois dela.

## Exemplos

Os testes precisam assinar como a transportadora. Em `tests/conftest.py`, acrescente os imports aos outros e o resto no fim:

```python
import base64
import hmac
import json

from app import clock

CARRIER_KEY = secrets.token_urlsafe(32)


def signed(notice, identifier="notice-1", key=CARRIER_KEY, moment=None):
    """What the carrier sends. It has its own code, so a mistake in the portal is not repeated here."""
    body, when = json.dumps(notice).encode(), str(clock.now() if moment is None else moment)
    seal = base64.b64encode(hmac.digest(key.encode(), f"{identifier}.{when}.".encode() + body, "sha256")).decode()
    return {"content": body, "headers": {
        "webhook-id": identifier, "webhook-timestamp": when, "webhook-signature": "v1," + seal}}


@pytest.fixture
def carrier_notice():
    return signed
```

Na fixture `portal`, abaixo dos outros `setenv`:

```python
    monkeypatch.setenv("STOCKGATE_CARRIER_KEYS", CARRIER_KEY)
```

A prova, em `tests/test_security.py`:

```python
def test_a_notice_is_signed_recent_and_new(visitor, log_in, carrier_notice):
    def deliver(notice):
        answer = visitor.post("/webhooks/deliveries", **notice)
        return answer.status_code, answer.json().get("status")

    delivered = {"order": 1, "status": "delivered"}
    good = carrier_notice(delivered)
    refused = [
        {"content": good["content"]},
        {**good, "content": good["content"].replace(b"1", b"3")},
        {**good, "headers": {**good["headers"], "webhook-id": "notice-2"}},
        carrier_notice(delivered, key="k" * 32),
        carrier_notice(delivered, moment=clock.now() - 6 * 60),
    ]
    assert [deliver(notice)[0] for notice in refused] == [401] * 5
    assert "12000 cents, approved" in log_in("ana").get("/orders/1").text
    assert [deliver(good), deliver(good)] == [(200, "received"), (200, "already received")]


def test_a_refused_change_does_not_use_the_notice(visitor, log_in, carrier_notice):
    notice = carrier_notice({"order": 2, "status": "sent"})
    assert visitor.post("/webhooks/deliveries", **notice).status_code == 409
    log_in("carla").post("/orders/2/approval", data={"price": "3500"})
    assert visitor.post("/webhooks/deliveries", **notice).json() == {"status": "received"}
```

Em `app/settings.py`, acrescente `CARRIER_KEYS = "STOCKGATE_CARRIER_KEYS"` ao lado de `CARRIERS`. Depois crie `app/signatures.py`:

```python
"""Notices of the carrier: signed, recent and new.

The headers are the ones of Standard Webhooks (https://www.standardwebhooks.com). The signature covers the
identifier, the time and the body, so none of them can change on the way.
"""
import base64
import hmac
import sqlite3

from fastapi import HTTPException, Request

from app import clock
from app.settings import CARRIER_KEYS, is_one_of, keys

# How far the two clocks may be from each other.
TOLERANCE = 5 * 60
LONGEST_ID = 100


def sign(key: str, notice: str, moment: str, body: bytes) -> str:
    text = f"{notice}.{moment}.".encode() + body
    return "v1," + base64.b64encode(hmac.digest(key.encode(), text, "sha256")).decode()


async def signed_notice(request: Request) -> tuple[str, bytes]:
    """Return the identifier and the body, exactly as they were signed. Nothing reads the body before this."""
    notice, moment = request.headers.get("webhook-id", ""), request.headers.get("webhook-timestamp", "")
    body = await request.body()
    # The sender may put more than one signature here, while a key takes the place of another.
    sent = request.headers.get("webhook-signature", "").split()[:5]
    expected = [sign(key, notice, moment, body) for key in keys(CARRIER_KEYS)]
    if not any([is_one_of(signature, expected) for signature in sent]):
        raise HTTPException(401, "Wrong signature")
    # From here on, the carrier wrote these texts.
    if not notice or len(notice) > LONGEST_ID or not moment.isdecimal() or len(moment) > 12 \
            or abs(clock.now() - int(moment)) > TOLERANCE:
        raise HTTPException(401, "Old or incomplete notice")
    return notice, body


def is_new(db: sqlite3.Connection, notice: str) -> bool:
    """Write the identifier down. It is saved together with the change, or neither of them is."""
    done = db.execute("INSERT INTO notices (id, at) VALUES (?, ?) ON CONFLICT DO NOTHING", (notice, clock.now()))
    return done.rowcount == 1
```

Em `app/partners.py`, importe `Depends` de `fastapi`, `ValidationError` de `pydantic`, e `is_new` e `signed_notice` de `app.signatures`. Substitua `delivery`:

```python
@router.post("/webhooks/deliveries")
def delivery(db: Database, signed: Annotated[tuple[str, bytes], Depends(signed_notice)]) -> dict[str, str]:
    """The carrier calls this address when a delivery changes."""
    identifier, body = signed
    try:
        notice = Delivery.model_validate_json(body)
    except ValidationError:
        raise HTTPException(422, "The notice needs an order and a status") from None
    if not is_new(db, identifier):
        # The carrier did not receive our first answer. The work is done, so it can stop trying.
        return {"status": "already received"}
    record_delivery(db, notice.order, notice.status)
    return {"status": "received"}
```

Em `app/database.py`, acrescente isto abaixo de `DOCUMENTS`, mude `FORMAT` para 7 e use `TABLES + DOCUMENTS + NOTICES +` em `prepare`. A segunda parte vai em `upgrade`, depois da etapa da versão 5:

```python
NOTICES = "CREATE TABLE notices (id TEXT PRIMARY KEY, at INTEGER NOT NULL);"
```

```python
        if version == 6:
            connection.execute(NOTICES)
            version = 7
```

Em `app/retention.py`, importe `signatures` de `app` e acrescente isto ao fim de `delete_old`:

```python
    # An older notice is refused by its time, so its identifier has no more use.
    db.execute("DELETE FROM notices WHERE at < ?", (now - 2 * signatures.TOLERANCE,))
```

Em `app/main.py`, importe `CARRIER_KEYS` e chame `keys(CARRIER_KEYS)` abaixo de `keys(FEED_KEYS)`. Agora os testes mais antigos. Eles falham porque foram escritos quando qualquer um podia ser a transportadora:

- Na tabela de `tests/test_access.py`, a linha de `/webhooks/deliveries` passa a ser `{VISITOR: {401}, SUPPLIER: {401}, STAFF: {401}}`. Nenhuma pessoa é a transportadora.
- Em `tests/test_portal.py`, `test_the_carrier_changes_the_status`. Em `tests/test_security.py`, `test_a_sent_order_does_not_change_its_price` e `test_the_notice_of_the_carrier_has_a_possible_number`. Em cada um, acrescente o parâmetro `carrier_notice` e troque `json=NOTICE` por `**carrier_notice(NOTICE)`, em que `NOTICE` é o dicionário que já está lá.
- `test_a_delivery_never_goes_back`, que está em `tests/test_access.py` e talvez também em `tests/test_security.py`, envia muitos avisos, então cada um precisa do próprio identificador. Acrescente `import secrets` ao arquivo e use o começo abaixo.
- Os dois testes que montam dados de uma etapa anterior precisam de `db.execute("DROP TABLE notices")` abaixo da linha de `DROP TABLE documents`.

```python
def test_a_delivery_never_goes_back(visitor, log_in, carrier_notice):
    def notice(order, status):
        new = carrier_notice({"order": order, "status": status}, secrets.token_hex(8))
        return visitor.post("/webhooks/deliveries", **new).status_code
```

Execute os testes e `check.py notice-without-a-signature`. Depois seja a transportadora. Crie uma chave de prática e ponha o mesmo valor, no lugar de `KEY`, em dois terminais. No Bash:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
export STOCKGATE_CARRIER_KEYS=KEY
```

No PowerShell, a segunda linha é outra:

```powershell
$env:STOCKGATE_CARRIER_KEYS = "KEY"
```

Inicie o portal em um terminal e no outro envie estes avisos:

```bash
cd ../application-security-study-guide/practice/m07/signed-webhooks
python send_notice.py 1 sent --id notice-7
python send_notice.py 1 sent --id notice-7
python send_notice.py 1 delivered --minutes-ago 10
python send_notice.py 1 delivered --change
python send_notice.py 2 sent
```

## Resultados esperados

Com o pedido 1 aprovado e o pedido 2 aberto, como nos dados do portal:

```text
notice-7 200 {"status":"received"}
notice-7 200 {"status":"already received"}
notice-1941d196 401 {"detail":"Old or incomplete notice"}
notice-4fde22a1 401 {"detail":"Wrong signature"}
notice-c8e69813 409 {"detail":"This order cannot have this status now"}
```

Os outros identificadores são aleatórios. O último aviso tem uma assinatura perfeita, e o portal ainda diz não: ninguém aprovou o pedido 2. O verificador mostra `0 problem(s)`.

## Erros comuns

Ler o JSON e escrevê-lo de novo antes do HMAC: um espaço muda, e um aviso bom é recusado. Conferir a assinatura só quando ela existe: quem não envia nenhuma entra. Confiar no cabeçalho `User-Agent` da transportadora: qualquer um o escreve. Um identificador novo a cada nova tentativa do mesmo aviso: o portal faz o trabalho duas vezes. "Old or incomplete notice" em todo aviso: compare os relógios das duas máquinas.

## Segurança

A chave da prática fica no histórico do seu terminal, então use-a só aqui. O programa `send_notice.py` chama só `127.0.0.1`. Uma biblioteca real do Standard Webhooks espera uma chave que começa com `whsec_`, seguida de bytes aleatórios em base64, e usa esses bytes. O nosso portal usa o texto da chave diretamente. Para falar com uma biblioteca assim, o portal teria que decodificar a chave dessa forma primeiro.

## Atividade guiada

1. Em `delivery`, guarde o resultado de `is_new` e chame `db.commit()` logo depois. Qual teste falha, e o que a transportadora veria na vida real? Desfaça.
2. A hora pode diferir em cinco minutos, mas os identificadores são guardados por dez. Imagine uma transportadora com o relógio quatro minutos adiantado e escreva o teste que falha quando `delete_old` usa só `signatures.TOLERANCE`. O relógio `moving` é do M03.
3. O sistema da transportadora foi invadido, e o atacante tem a chave. O que ele consegue fazer no Stockgate, o que não consegue, e o que a Nortefrio faz primeiro?

Compare com a [resposta](../answers/README.pt-BR.md#webhooks-assinados).

## Resumo

Calcule o HMAC sobre o corpo bruto, com o identificador e a hora. Recuse o que é antigo e faça cada aviso uma vez, na mesma transação da mudança dele. Depois aplique as regras do negócio, porque um remetente verdadeiro ainda pode estar errado.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Um cliente externo seguro](../a-safe-outgoing-client/README.pt-BR.md) · [Próxima: Limites para o trabalho caro](../limits-on-expensive-work/README.pt-BR.md)

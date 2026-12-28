# Eventos que merecem alerta

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Registrar eventos de segurança sem segredos e criar um alerta que alguém vai ler

## Pré-requisitos

[Verificações de segurança no pipeline](../security-checks-in-the-pipeline/README.pt-BR.md). Opcional: [observabilidade](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m06/observability/README.pt-BR.md) no guia de HTTP, sobre logs com um ID de requisição.

## Conceitos

O seu portal recusa os ataques dos últimos sete módulos e não conta a ninguém. Alguém pode tentar senhas a noite toda, e de manhã só há uma linha com `401`, sem um nome. Esta é a última falha plantada, `attack-without-a-trace`. Há dois trabalhos aqui: escrever o que aconteceu e fazer alguém olhar.

**Um evento** responde quando, o quê, quem, de onde e sobre qual pedido. Registre os logins, as mudanças de uma conta, as aprovações e as recusas. Quatro regras:

- **Nunca o segredo, nem o errado.** Uma senha errada muitas vezes é a certa com uma letra trocada, ou a senha de outro site.
- **Só um nome que existe.** As pessoas digitam a senha no campo do nome. O log diz "a name that does not exist", e não o que foi digitado.
- **Um evento, uma linha de JSON.** Um visitante que envia uma quebra de linha não consegue inventar um segundo evento.
- **Com um fim.** Nomes e endereços são dados pessoais. Os nossos ficam 90 dias, porque ataques muitas vezes são percebidos semanas depois.

**Um alerta** não é um evento. Uma senha errada é uma manhã normal. Um alerta é uma pequena história, como "muitas recusas e depois um login que funcionou", e diz o que fazer primeiro. Um alerta sem ação, ou que toca todo dia, logo é ignorado.

## Exemplos

A prova, em `tests/test_security.py`. A fixture `caplog` do pytest tem as linhas do log:

```python
def test_a_refused_login_leaves_a_trace(visitor, caplog):
    visitor.post("/login", data={"name": "ana", "password": "river-lamp-43"})
    assert "login_refused" in caplog.text
    assert "river-lamp" not in caplog.text
```

Crie `app/events.py`:

```python
"""The security log: what happened, when, from where and to whom. It never has a password, a code or a text of a form.

Each event is one line of JSON in `events/<day>.jsonl`, inside the data folder, and also in the common log.
"""
import json
import logging
import threading
from datetime import UTC, datetime, timedelta
from pathlib import Path

from fastapi import Request

from app import clock

KEEP_DAYS = 90
# These refusals have a name of their own. The others are `request_refused`, with the address and the status.
NAMES = {
    ("POST /login", 401): "login_refused",
    ("POST /login", 429): "login_blocked",
    ("GET /feed/orders", 401): "feed_refused",
    ("POST /webhooks/deliveries", 401): "notice_refused",
}
log = logging.getLogger("stockgate.events")
one_at_a_time = threading.Lock()


def record(request: Request, event: str, who: str | None = None, **facts: str | int) -> None:
    """Write one event. If it cannot be written, the request fails: an action without a trace is not accepted."""
    person = getattr(request.state, "person", None)
    line = json.dumps({
        "at": datetime.fromtimestamp(clock.now(), UTC).isoformat(),
        "event": event,
        "who": who or (person["name"] if person else None),
        "from": request.client.host if request.client else None,
        **facts})
    folder: Path = request.app.state.folder / "events"
    with one_at_a_time:
        folder.mkdir(exist_ok=True)
        with (folder / f"{day(0)}.jsonl").open("a", encoding="utf-8") as file:
            file.write(line + "\n")
    log.warning("%s", line)


def record_refusal(request: Request, status: int) -> None:
    """Every refusal of the portal passes here, so a new function has a trace without anyone remembering it."""
    route = getattr(request.scope.get("route"), "path", None)
    if route is None:
        # The address does not exist. Programs that visit every machine cause these all day.
        return
    address = f"{request.method} {route}"
    event = NAMES.get((address, status))
    known = getattr(request.state, "person", None) is not None
    if event is None and not (status in (403, 413, 429, 503) or status == 404 and known):
        return
    facts: dict[str, str | int] = {"address": address, "status": status}
    if "order_id" in request.path_params:
        # What the visitor typed there, but never longer than a number.
        facts["order"] = str(request.path_params["order_id"])[:20]
    record(request, event or "request_refused", getattr(request.state, "tried", None), **facts)


def day(ago: int) -> str:
    return (datetime.fromtimestamp(clock.now(), UTC) - timedelta(days=ago)).strftime("%Y-%m-%d")


def delete_old(folder: Path) -> None:
    """The log has names and addresses of people, so it also has an end."""
    for file in (folder / "events").glob("????-??-??.jsonl"):
        if file.stem < day(KEEP_DAYS):
            file.unlink()
```

Chamar `record` antes de cada `raise` funcionaria até alguém esquecer um. Todas as recusas do portal são uma `HTTPException`, então um só lugar vê todas. Em `app/main.py`, acrescente os imports, apague a marca da falha e coloque o handler dentro de `create_app`, depois de `only_this_machine`:

```python
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exception_handlers import http_exception_handler

from app.events import record, record_refusal


    @app.exception_handler(HTTPException)
    async def refusal(request: Request, error: HTTPException) -> Response:
        record_refusal(request, error.status_code)
        return await http_exception_handler(request, error)
```

Em `only_this_machine`, acrescente esta linha depois da que cria `reference`:

```python
            record(request, "internal_error", reference=reference)
```

Em `app/access.py`, o `login` agora procura a pessoa primeiro, para saber que nome pode ser escrito. Acrescente os dois imports e substitua a função:

```python
from app.events import delete_old as delete_old_events
from app.events import record


@router.post("/login")
def login(request: Request, db: Database, name: Annotated[str, Form(max_length=100)],
          password: Annotated[str, Form(max_length=1000)], code: Annotated[str, Form(max_length=10)] = "") -> Response:
    person = db.execute("SELECT * FROM people WHERE name = ?", (name,)).fetchone()
    # People sometimes type the password in the field of the name, so the log only receives a name that exists.
    request.state.tried = person["name"] if person else "a name that does not exist"
    count_try(db, request, name)
    with PASSWORDS.one():
        right = check_password(password, person["password"] if person else None)
    # One answer for every mistake, so that nobody learns which part was right.
    if not right or person is None or (
            person["second_factor"] and not use_code(db, person["id"], person["second_factor"], code)):
        raise HTTPException(401, "Wrong name, password or code")
    if is_old(person["password"]):
        # Only now the portal knows the password, so this is the moment to store it in the new way.
        db.execute("UPDATE people SET password = ? WHERE id = ?", (hash_password(password), person["id"]))
    delete_old(db)
    delete_old_events(request.app.state.folder)
    record(request, "login_accepted", person["name"])
    forget_tries(db, request, name)
    response = go_to("/orders")
    sessions.start(db, request, response, person["id"])
    return response
```

As outras ações precisam de uma linha cada. Onde a função ainda não recebe `request: Request` (`logout_everywhere`, `reset` e `approve`), acrescente-o como primeiro parâmetro. Acrescente também `from app.events import record` nos outros dois arquivos:

```python
# app/access.py
record(request, "sessions_ended")                      # logout_everywhere, after sessions.end_all
record(request, "reset_asked", person["name"])         # forgot, the first line inside the if
record(request, "password_changed", person["name"])    # reset, before the return
# app/second_factor.py
record(request, "second_factor_on")                    # turn_on, before the return
record(request, "second_factor_off")                   # turn_off, before the return
# app/orders.py
record(request, "price_approved", order=order_id, price=price)    # approve, before the return
```

Agora o leitor. O `app/alerts.py` lê o arquivo de um ou mais dias. Esta é uma das quatro histórias dele, e a função `close` entrega os eventos da mesma pessoa nos últimos 10 minutos:

```python
    for name, group in close([event for event in events if event in refused or event["event"] == "login_accepted"], "who"):
        tries = sum(event in refused for event in group)
        if group[-1]["event"] == "login_accepted" and tries >= 4:
            found.append(f"{name} entered after {tries} refused logins. Ask {name} by another channel, and end the sessions")
```

As outras três têm a mesma forma. Copie o arquivo e os testes da etapa e leia os dois:

```bash
cp ../application-security-study-guide/stockgate/1.0/app/alerts.py app/
cp ../application-security-study-guide/stockgate/1.0/tests/test_events.py tests/
```

O portal agora escreve em uma pasta nova, `events`, dentro da pasta dos dados. Se você tem um teste do M07 que lista todos os arquivos dali, como `test_a_name_is_never_a_path`, ele precisa ignorar essa pasta. Acrescente a linha depois da que monta a lista `files`:

```python
    files = [file for file in files if not file.startswith("events/")]
```

Execute os testes e o verificador e depois ataque o seu próprio portal. No navegador, entre como Ana com uma senha errada quatro vezes e depois com a certa. Em outro terminal, com a data de hoje no nome do arquivo (a data é em UTC):

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py attack-without-a-trace
python -m app.alerts data/events/2026-12-28.jsonl
```

## Resultados esperados

Antes da mudança, o verificador diz `attack-without-a-trace: the attack still works`. Depois dela:

```text
1 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

O arquivo tem uma linha para cada login. Estas são a última recusa e o login que funcionou, e depois a resposta dos alertas:

```text
{"at": "2026-12-28T19:42:59+00:00", "event": "login_refused", "who": "ana", "from": "127.0.0.1", "address": "POST /login", "status": 401}
{"at": "2026-12-28T19:43:00+00:00", "event": "login_accepted", "who": "ana", "from": "127.0.0.1"}

ALERT: ana entered after 4 refused logins. Ask ana by another channel, and end the sessions
1 alert(s)
```

## Erros comuns

Escrever o evento com `info`: a configuração comum do Python só mostra avisos, então a linha nunca aparece. Escrever o nome antes de saber que ele existe. Registrar cada página aberta: a linha importante some entre milhares. Um alerta que só diz "atividade suspeita". Acreditar que o portal lê os alertas por você: o `app.alerts` roda quando alguém o executa, então um serviço real precisa de um agendamento e de uma pessoa de plantão.

## Segurança

Ataque só o seu próprio portal. O log é sensível: ele diz quem trabalha quando, e de onde. Dê acesso a poucas pessoas. E quem controla a máquina consegue apagar o log, então um serviço real envia uma cópia para outro lugar, onde o portal pode acrescentar linhas e não apagar.

## Atividade guiada

1. Para cada caso, decida: nenhum registro, um evento, ou um evento e um alerta. Escreva a primeira ação de cada alerta: (a) uma senha errada; (b) a Ana desliga o segundo fator; (c) um programa pede `/wp-login.php`, que não existe; (d) três avisos de entrega com assinatura errada em cinco minutos; (e) a Carla aprova um preço; (f) alguém entra como Bruno depois de quatro recusas.
2. Tente uma senha errada para o Bruno seis vezes no seu portal. Preveja os eventos e os alertas e depois olhe. Você concorda com a regra?
3. Um atacante que conhece os 10 minutos tenta uma senha a cada 11 minutos. Proponha uma história que veja esse atacante e diga que pessoa normal ela também acusaria.

Compare com a [resposta](../answers/README.pt-BR.md#eventos-que-merecem-alerta).

## Resumo

Registre quem, o quê, quando, de onde e qual pedido, em um só lugar e sem nenhum segredo. Transforme poucas histórias em alertas, cada um com uma primeira ação e um leitor. Um limite baixo cansa as pessoas, e um alto fica quieto durante o ataque. Ajuste com dias reais.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Verificações de segurança no pipeline](../security-checks-in-the-pipeline/README.pt-BR.md) · [Próxima: Receber o aviso de uma falha](../receiving-a-report/README.pt-BR.md)

# Falhar com segurança

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Fazer o serviço recusar, e não permitir, quando uma conferência não pode ser feita

## Pré-requisitos

[Limites para o trabalho caro](../limits-on-expensive-work/README.pt-BR.md).

## Conceitos

Toda defesa deste guia é uma conferência, e uma conferência é código que pode falhar. O banco está travado, falta uma chave, um nome não resolve, alguém escreveu `On` no lugar de `on`. A pergunta desta aula é o que o visitante recebe nesse momento.

**Falhar aberto** significa que a porta se abre quando a conferência não pode ser feita. Raramente é uma decisão. Vem de um `except` que esconde um erro, de um `return True` no fim ou de um valor padrão. Também é silencioso: o serviço funciona bem, e ninguém percebe que ele parou de conferir. O OWASP Top 10 de 2025 o inclui na categoria [Mishandling of Exceptional Conditions](https://top10.owasp.org/2025/A10_2025-Mishandling_of_Exceptional_Conditions/).

Falhar com segurança tem três regras:

- **Comece do não.** Só uma resposta completa e positiva abre a porta. Sem papel, sem chave, sem data: não.
- **Deixe o erro subir.** Uma exceção encerra a requisição, e o que não foi salvo se perde. O visitante recebe um 500 com uma referência, e o log tem os detalhes.
- **Recuse uma configuração errada no início.** Um portal que não inicia é notado em um minuto. Um portal que não confere nada talvez seja notado em um ano.

O custo é real: quando a conferência está quebrada, pessoas honestas também ficam de fora. Para um login ou um pagamento, esse é o preço certo. Para um enfeite da página, não é.

## Exemplos

Como o seu portal se comporta? Este teste quebra uma conferência de cada vez. Acrescente o import aos outros em `tests/test_security.py`:

```python
from app.main import create_app


def broken(*arguments, **options):
    raise OSError("the check cannot be made")


def test_a_check_that_fails_never_opens_the_door(log_in, carrier_notice, monkeypatch):
    ana = log_in("ana")
    notice = carrier_notice({"order": 1, "status": "delivered"})
    monkeypatch.setenv("STOCKGATE_CARRIERS", "https://tracking.example")
    with monkeypatch.context() as change:
        change.setattr("app.sessions.find_person", broken)
        assert ana.get("/orders").status_code == 500
    with monkeypatch.context() as change:
        change.setattr("app.partners.is_new", broken)
        assert ana.post("/webhooks/deliveries", **notice).status_code == 500
    with monkeypatch.context() as change:
        change.setattr(socket, "getaddrinfo", broken)
        assert track(ana, "https://tracking.example/").status_code == 400
    monkeypatch.setenv("STOCKGATE_CARRIER_KEYS", "")
    assert ana.post("/webhooks/deliveries", **notice).status_code == 401
    assert "12000 cents, approved" in ana.get("/orders/1").text


@pytest.mark.parametrize("name, value", [
    ("STOCKGATE_CARRIER_KEYS", "short"), ("STOCKGATE_CARRIERS", "http://tracking.example"),
    ("STOCKGATE_CARRIERS", "tracking.example")])
def test_a_wrong_setting_stops_the_start(portal, monkeypatch, name, value):
    monkeypatch.setenv(name, value)
    with pytest.raises((RuntimeError, ValueError)):
        create_app()
```

Antes de executar, anote que status você espera. Depois veja a terceira regra à mão. No Bash:

```bash
STOCKGATE_CARRIERS=http://tracking.example python -m app
```

No PowerShell, a última linha tira a configuração de novo:

```powershell
$env:STOCKGATE_CARRIERS = "http://tracking.example"
python -m app
Remove-Item Env:STOCKGATE_CARRIERS
```

E agora o módulo inteiro:

```bash
python ../application-security-study-guide/practice/check.py M07
```

## Resultados esperados

Desta vez os testes passam logo. Você construiu essas conferências nas últimas aulas para começarem do não, e agora um teste vai perceber se alguém mudar isso. O portal não inicia com a configuração errada. A última linha do erro:

```text
RuntimeError: Each address of STOCKGATE_CARRIERS needs https. Only 127.0.0.1 may use http, for the practice
```

E o verificador:

```text
4 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

Só uma falha plantada continua aberta no seu portal, `attack-without-a-trace`, e o M08 a fecha.

## Erros comuns

`except Exception: pass` em volta de uma conferência: todo erro futuro vira um sim. Um padrão como `DEBUG = os.environ.get("DEBUG", "on")`: quem esquece a configuração recebe o lado perigoso. Testar só o dia bom: todas as funções da atividade abaixo passam em um teste assim. Falhar com segurança e não avisar ninguém: as pessoas honestas esperam do lado de fora até alguém ler o log.

## Segurança

Quebre as conferências só nos seus testes e na sua cópia. Desligar uma conferência em um serviço real "por um minuto", para ver o que acontece, abre a porta para todos durante esse minuto.

## Atividade guiada

1. Copie a pasta `application-security-study-guide/practice/m07/failing-safely` para `my-checks`, entre nela e execute `python try_checks.py`. Ele chama seis funções de `checks.py` em um dia bom e em um ruim. Conserte as que abrem a porta e deixe pelo menos uma como está, com o seu motivo. Não abra `fixed.py` ainda.
2. Em `app/signatures.py`, ponha `expected and` depois de `if`, na linha de `not any`, "para o portal funcionar sem chave". Qual teste pega isso? Desfaça. Depois, em `check_access`, faça um `OSError` de `find_person` executar só `return`. Os testes pegam este? Explique o que você vê e desfaça.
3. Compare o seu portal com a etapa pronta. Copie o teste dela e olhe as diferenças:

```bash
cp ../application-security-study-guide/stockgate/0.6/tests/test_integrations.py tests/
python -m pytest -q
git diff --no-index --stat app ../application-security-study-guide/stockgate/0.6/app
```

Compare com a [resposta](../answers/README.pt-BR.md#falhar-com-segurança).

## Resumo

Para cada conferência, pergunte o que acontece quando ela não pode ser feita. Comece do não, deixe o erro subir e recuse iniciar com uma configuração errada. Teste também o dia ruim. Só abra a porta em um erro para algo que não protege nada.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Limites para o trabalho caro](../limits-on-expensive-work/README.pt-BR.md)

# Fallar de forma segura

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Hacer que el servicio rechace, y no permita, cuando no se puede hacer una comprobación

## Prerrequisitos

[Límites para el trabajo costoso](../limits-on-expensive-work/README.es.md).

## Conceptos

Toda defensa de esta guía es una comprobación, y una comprobación es código que puede fallar. La base de datos está bloqueada, falta una clave, un nombre no se resuelve, alguien escribió `On` en el lugar de `on`. La pregunta de esta lección es qué recibe el visitante en ese momento.

**Fallar abierto** significa que la puerta se abre cuando la comprobación no se puede hacer. Rara vez es una decisión. Viene de un `except` que esconde un error, de un `return True` al final o de un valor por defecto. También es silencioso: el servicio funciona bien, y nadie nota que dejó de comprobar. El OWASP Top 10 de 2025 lo incluye en la categoría [Mishandling of Exceptional Conditions](https://top10.owasp.org/2025/A10_2025-Mishandling_of_Exceptional_Conditions/).

Fallar de forma segura tiene tres reglas:

- **Empieza por el no.** Solo una respuesta completa y positiva abre la puerta. Sin rol, sin clave, sin fecha: no.
- **Deja que el error suba.** Una excepción termina la petición, y lo que no se guardó se pierde. El visitante recibe un 500 con una referencia, y el log tiene los detalles.
- **Rechaza una configuración equivocada al inicio.** Un portal que no inicia se nota en un minuto. Un portal que no comprueba nada quizá se note en un año.

El costo es real: cuando la comprobación está rota, las personas honestas también quedan fuera. Para un inicio de sesión o un pago, es el precio correcto. Para un adorno de la página, no lo es.

## Ejemplos

¿Cómo se comporta tu portal? Esta prueba rompe una comprobación a la vez. Agrega el import a los otros en `tests/test_security.py`:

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

Antes de ejecutarla, anota qué status esperas. Después mira la tercera regla a mano. En Bash:

```bash
STOCKGATE_CARRIERS=http://tracking.example python -m app
```

En PowerShell, la última línea quita la configuración de nuevo:

```powershell
$env:STOCKGATE_CARRIERS = "http://tracking.example"
python -m app
Remove-Item Env:STOCKGATE_CARRIERS
```

Y ahora el módulo entero:

```bash
python ../application-security-study-guide/practice/check.py M07
```

## Resultados esperados

Esta vez las pruebas pasan enseguida. Construiste estas comprobaciones en las últimas lecciones para que empiecen por el no, y ahora una prueba notará si alguien cambia eso. El portal no inicia con la configuración equivocada. La última línea del error:

```text
RuntimeError: Each address of STOCKGATE_CARRIERS needs https. Only 127.0.0.1 may use http, for the practice
```

Y el verificador:

```text
4 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

Solo un fallo plantado sigue abierto en tu portal, `attack-without-a-trace`, y M08 lo cierra.

## Errores comunes

`except Exception: pass` alrededor de una comprobación: todo error futuro se vuelve un sí. Un valor por defecto como `DEBUG = os.environ.get("DEBUG", "on")`: quien olvida la configuración recibe el lado peligroso. Probar solo el día bueno: todas las funciones de la actividad de abajo pasan una prueba así. Fallar de forma segura y no avisar a nadie: las personas honestas esperan fuera hasta que alguien lea el log.

## Seguridad

Rompe las comprobaciones solo en tus pruebas y en tu copia. Apagar una comprobación en un servicio real "por un minuto", para ver qué pasa, abre la puerta a todos durante ese minuto.

## Actividad guiada

1. Copia la carpeta `application-security-study-guide/practice/m07/failing-safely` a `my-checks`, entra en ella y ejecuta `python try_checks.py`. Llama a seis funciones de `checks.py` en un día bueno y en uno malo. Repara las que abren la puerta, y deja al menos una como está, con tu motivo. No abras `fixed.py` todavía.
2. En `app/signatures.py`, pon `expected and` después de `if`, en la línea de `not any`, "para que el portal funcione sin clave". ¿Qué prueba lo detecta? Deshazlo. Después, en `check_access`, haz que un `OSError` de `find_person` ejecute solo `return`. ¿Lo detectan las pruebas? Explica lo que ves, y deshazlo.
3. Compara tu portal con la etapa terminada. Copia su prueba y mira las diferencias:

```bash
cp ../application-security-study-guide/stockgate/0.6/tests/test_integrations.py tests/
python -m pytest -q
git diff --no-index --stat app ../application-security-study-guide/stockgate/0.6/app
```

Compara con la [respuesta](../answers/README.es.md#fallar-de-forma-segura).

## Resumen

Para cada comprobación, pregunta qué pasa cuando no se puede hacer. Empieza por el no, deja que el error suba, y niégate a iniciar con una configuración equivocada. Prueba también el día malo. Abre la puerta ante un error solo para algo que no protege nada.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Límites para el trabajo costoso](../limits-on-expensive-work/README.es.md)

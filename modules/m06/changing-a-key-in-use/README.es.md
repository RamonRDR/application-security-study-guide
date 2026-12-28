# Cambiar una clave en uso

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Sustituir una clave por pasos, sin rechazar ninguna petición válida

## Prerrequisitos

[Comprobar el otro lado](../checking-the-other-side/README.es.md). Vuelves a la carpeta `my-stockgate`.

## Conceptos

El sistema de contabilidad lee `/feed/orders` con una clave, y esa clave es una línea de `app/partners.py`. Todos los que alguna vez leyeron el código la tienen, y también está en cada copia, incluidas las de seguridad. Y no cambia sin una versión nueva del portal, así que nadie la cambia.

La primera mitad de la corrección es sacar la clave del código. El portal la lee de una variable del equipo, y sin clave no hay feed. Una clave por defecto "para facilitar" sería el mismo fallo otra vez.

La segunda mitad es poder cambiarla. El portal y el sistema de contabilidad no se actualizan en el mismo segundo. Si uno cambia primero, se rechazan peticiones válidas hasta que el otro lo siga. Así que el portal acepta dos claves durante algunos días:

| Etapa | El portal acepta | El socio envía |
|---|---|---|
| 1. Antes | Vieja | Vieja |
| 2. El portal conoce la nueva | Vieja y nueva | Vieja |
| 3. El socio cambia, cualquier día | Vieja y nueva | Nueva |
| 4. El portal olvida la vieja | Nueva | Nueva |

El cambio termina solo en la etapa 4. Este orden es para un cambio planeado. Cuando un extraño tiene la clave vieja, quítala de inmediato y acepta que se rechacen algunas peticiones válidas. Es el caso de `practice-feed-key`, que estaba en el código.

## Ejemplos

La demostración, en `tests/test_security.py`:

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

Agrega esto a `app/settings.py`, con los dos imports al inicio:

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

Un `==` común puede detenerse en la primera letra distinta, y el tiempo dice cuánto de un intento era correcto. `hmac.compare_digest` se hizo para no decirlo. En `app/partners.py`, borra el comentario del fallo y la línea `FEED_KEY`, y cambia el principio de `feed`:

```python
from app.settings import FEED_KEYS, is_one_of, keys


@router.get("/feed/orders")
def feed(db: Database, x_feed_key: Annotated[str, Header()] = "") -> list[dict[str, str | int]]:
    """The accounting system of the company reads every order here."""
    if not is_one_of(x_feed_key, keys(FEED_KEYS)):
        raise HTTPException(401, "Wrong key")
    return [dict(row) for row in every_order(db)]
```

En `app/main.py`, una mala configuración detiene el portal al inicio, y no en la primera petición. Cambia el import y pon la segunda parte después de `prepare(app.state.folder)`:

```python
from app.settings import FEED_KEYS, data_folder, keys
```

```python
    # A wrong setting stops the portal at the start, and not at the first request.
    keys(FEED_KEYS)
```

Las pruebas necesitan una clave que nadie copió. En `tests/conftest.py`, agrega el import, la clave y la fixture `feed_key`:

```python
import secrets

# Made for each run of the tests, so there is no key to copy.
FEED_KEY = secrets.token_urlsafe(32)


@pytest.fixture
def feed_key() -> str:
    return FEED_KEY
```

En la fixture `portal`, debajo del otro `setenv`:

```python
    monkeypatch.setenv("STOCKGATE_FEED_KEYS", FEED_KEY)
```

Las pruebas más viejas que envían `practice-feed-key` y esperan los pedidos ahora fallan, por un buen motivo. Una es `test_the_feed_needs_its_key`, en `tests/test_portal.py`, y puedes tener otra de M04. En cada una, agrega el parámetro `feed_key` a la función y envía `{"X-Feed-Key": feed_key}`.

Para usar el feed, crea una clave e inicia el portal en la misma terminal. La clave no aparece en el historial de los comandos. En Bash:

```bash
export STOCKGATE_FEED_KEYS="$(python -c "import secrets; print(secrets.token_urlsafe(32))")"
python -m app
```

En PowerShell:

```powershell
$env:STOCKGATE_FEED_KEYS = python -c "import secrets; print(secrets.token_urlsafe(32))"
python -m app
```

## Resultados esperados

Antes de la corrección, la clave del código abre el feed:

```text
E       AssertionError: assert 200 == 401
```

Después de ella, las pruebas pasan, y el verificador no encuentra problemas en `key-in-the-code`. Con una clave demasiado corta, como `short-key`, el portal no inicia. La última línea del error, sin el valor:

```text
RuntimeError: Each key of STOCKGATE_FEED_KEYS needs at least 32 characters
```

Los comandos se ejecutaron en Bash. El de PowerShell no se ejecutó aquí.

## Errores comunes

Poner la clave en un archivo `settings.json` y hacer commit de él: salió de un archivo del código y entró en otro. Aceptar cualquier clave cuando la variable está vacía: una configuración olvidada abre todos los pedidos. Iniciar el portal en otra terminal: la variable pertenece a la terminal donde la escribiste. Detenerse en la etapa 3 porque "todo funciona": la clave vieja abre la puerta durante años.

## Seguridad

Una variable es mejor que el código, y no es una caja fuerte. Los programas iniciados por la misma persona pueden leerla, y una página de error que lista las configuraciones la muestra. Los servicios reales suelen usar un servicio de secretos, que también registra quién leyó cada uno. Nunca envíes una clave por chat ni por correo.

## Actividad guiada

1. Un colega escribió este plan: "El lunes, el portal cambia a la clave nueva. El martes, el sistema de contabilidad cambia. El viernes, borramos la clave vieja de nuestras notas." ¿Qué peticiones se rechazan, y cuándo? Reescribe el plan.
2. Antes de la etapa 4, ¿cómo sabes que nadie usa la clave vieja? Decide que la vieja es siempre la primera de la lista, y haz que el portal escriba un aviso en el log cuando se usa mientras hay dos. El log no debe tener la clave. Escribe la prueba primero, con `caplog`.
3. Pasa una semana sin ningún aviso. ¿Es seguro quitar la clave vieja? Nombra un caso en que no lo es.

Compara con la [respuesta](../answers/README.es.md#cambiar-una-clave-en-uso).

## Resumen

Guarda las claves fuera del código, rechaza todo cuando no hay ninguna y acepta dos mientras ocurre un cambio. Primero el lado que comprueba conoce la clave nueva, después el lado que envía cambia, y al final la vieja deja de funcionar. Si la vieja se filtró, salta la espera.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Comprobar el otro lado](../checking-the-other-side/README.es.md) · [Siguiente: Un secreto en el historial](../a-secret-in-the-history/README.es.md)

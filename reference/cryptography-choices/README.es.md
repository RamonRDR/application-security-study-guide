# Elecciones de criptografía

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Qué herramienta responde a cada pregunta, de un hash a un certificado, y cómo guardar y cambiar su clave.

## Cryptographic Hash

Responde "¿es el mismo contenido?" con una huella digital corta que cualquiera puede calcular. SHA-256 es una elección común.

**Forma**

```python
hashlib.sha256(content).hexdigest()
```

**Ejemplo**

```python
def fingerprint(message):
    """A hash. Anyone can calculate it."""
    return hashlib.sha256(message).hexdigest()
```

**Cuidado:** No dice quién hizo el contenido. Un atacante que cambia el mensaje calcula el hash otra vez. También es demasiado rápido para contraseñas.

**Aprende:** [Hash, firma o cifrado](../../modules/m06/choosing-the-right-tool/README.es.md) · [Documentación](https://csrc.nist.gov/pubs/fips/180-4/upd1/final)

## HMAC

Responde "¿esto vino de alguien que tiene nuestra clave, sin cambios?". Los dos lados tienen la misma clave.

**Forma**

```python
hmac.digest(key, message, "sha256")
```

**Ejemplo**

```python
def seal(message, key):
    """An HMAC. Only who has the key can calculate it."""
    return hmac.digest(key, message, "sha256").hex()
```

**Cuidado:** No juntes la clave y el mensaje en un hash común. Y quien puede comprobar un HMAC también puede hacer uno, así que no prueba cuál de los lados lo hizo.

**Aprende:** [Hash, firma o cifrado](../../modules/m06/choosing-the-right-tool/README.es.md) · [Documentación](https://docs.python.org/3/library/hmac.html)

## Digital Signature

Responde "¿quién hizo esto?" para personas que no deben poder hacerlo. La clave privada firma, y la clave pública comprueba.

**Forma**

```text
private key, only with the author: sign(message)
public key, with everyone:         verify(signature, message)
```

**Ejemplo**

```python
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

private_key = Ed25519PrivateKey.generate()
signature = private_key.sign(b"Paper boxes: 12000")
private_key.public_key().verify(signature, b"Paper boxes: 12000")  # raises InvalidSignature when it is wrong
```

**Cuidado:** La clave pública debe llegar por un camino en el que confías, o compruebas la firma del atacante. Python solo no firma: el paquete `cryptography`, que Stockgate no usa, sí.

**Aprende:** [Hash, firma o cifrado](../../modules/m06/choosing-the-right-tool/README.es.md) · [Documentación](https://cryptography.io/en/latest/hazmat/primitives/asymmetric/ed25519/)

## Fernet

Cifra un texto con una clave, para que solo quien tiene la clave lo lea, y nota cuando alguien lo cambió. Es parte del paquete `cryptography`.

**Forma**

```python
token = Fernet(key).encrypt(content)
content = Fernet(key).decrypt(token)
```

**Ejemplo**

```python
from cryptography.fernet import Fernet

key = Fernet.generate_key()  # it lives outside the database that has the token
token = Fernet(key).encrypt(b"account of Serra Azul")
assert Fernet(key).decrypt(token) == b"account of Serra Azul"
```

**Cuidado:** Una clave al lado de los datos no protege nada: quien copia uno copia los dos. Si la clave se pierde, nadie vuelve a abrir los datos. No cifres contraseñas: usa un hash lento.

**Aprende:** [Hash, firma o cifrado](../../modules/m06/choosing-the-right-tool/README.es.md) · [Documentación](https://cryptography.io/en/latest/fernet/)

## secrets Module

Crea valores aleatorios que nadie puede predecir, para una sesión, un código o una clave.

**Forma**

```python
secrets.token_urlsafe(32)
secrets.token_hex(16)
secrets.choice(options)
```

**Ejemplo**

```python
code = secrets.token_urlsafe(32)
```

**Cuidado:** No uses `random`, el reloj o un UUID para abrir una puerta. Cuenta cuántos valores eran posibles, y no mires si el texto parece extraño.

**Aprende:** [Números que nadie adivina](../../modules/m06/numbers-nobody-can-guess/README.es.md) · [Documentación](https://docs.python.org/3/library/secrets.html)

## hmac.compare_digest

Compara dos secretos sin detenerse en la primera letra distinta, para que el tiempo no diga cuánto de un intento era correcto.

**Forma**

```python
hmac.compare_digest(sent_bytes, expected_bytes)
```

**Ejemplo**

```python
def is_one_of(sent: str, accepted: list[str]) -> bool:
    """Without a configured key, the answer is always no. The comparison looks at every key until its end."""
    digest = hashlib.sha256(sent.encode()).digest()
    return any([hmac.compare_digest(digest, hashlib.sha256(key.encode()).digest()) for key in accepted])
```

**Cuidado:** Con textos acepta solo ASCII, y una letra como `ñ` enviada por un visitante causa un error. Convierte antes los dos lados en bytes.

**Aprende:** [Cambiar una clave en uso](../../modules/m06/changing-a-key-in-use/README.es.md) · [Documentación](https://docs.python.org/3/library/hmac.html)

## ssl.create_default_context

Prepara un cliente que comprueba quién firmó el certificado del otro lado, sus fechas y su nombre, antes de enviar nada.

**Forma**

```python
context = ssl.create_default_context()
context.load_verify_locations("authority-of-the-company.pem")
```

**Ejemplo**

```python
connection.sock = ssl.create_default_context().wrap_socket(plain, server_hostname=host)
```

**Cuidado:** `verify=False` y `CERT_NONE` mantienen el cifrado y aceptan a cualquiera, incluso a un atacante en el medio. Cuando se rechaza un servidor bueno, agrega su autoridad a ese cliente.

**Aprende:** [Comprobar el otro lado](../../modules/m06/checking-the-other-side/README.es.md) · [Documentación](https://docs.python.org/3/library/ssl.html)

## Secret Outside the Code

Lee una clave de los ajustes de la máquina, para que una copia del código no abra nada y la clave pueda cambiar sin una versión nueva.

**Forma**

```python
key = os.environ.get("NAME_OF_THE_SETTING", "")
```

**Ejemplo**

```python
found = [key.strip() for key in os.environ.get(name, "").split(",") if key.strip()]
if any(len(key) < SHORTEST_KEY for key in found):
    # The message has the name of the variable, and never its value.
    raise RuntimeError(f"Each key of {name} needs at least {SHORTEST_KEY} characters")
```

**Cuidado:** Sin el ajuste, rechaza a todos: una clave por defecto es otra vez una clave en el código. Otros programas de la misma persona todavía pueden leer una variable, así que un servicio real suele usar un servicio de secretos.

**Aprende:** [Cambiar una clave en uso](../../modules/m06/changing-a-key-in-use/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

## Key Rotation

Cambia una clave sin rechazar una petición válida: el lado que comprueba acepta dos claves mientras el otro lado cambia.

**Forma**

```text
1. the side that checks accepts the old and the new
2. the side that sends changes to the new
3. the side that checks forgets the old
```

**Ejemplo**

```text
STOCKGATE_FEED_KEYS = old key,new key    while the accounting system changes
STOCKGATE_FEED_KEYS = new key            the end of the change
```

**Cuidado:** El cambio termina solo cuando la clave antigua deja de funcionar. Si un extraño la tiene, quítala de inmediato y acepta que se rechacen algunas peticiones válidas.

**Aprende:** [Cambiar una clave en uso](../../modules/m06/changing-a-key-in-use/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Key_Management_Cheat_Sheet.html)

---

[Guía](../../docs/localized/README.es.md) · [Referencia](../README.es.md) · [Anterior: Encabezados de seguridad](../security-headers/README.es.md) · [Siguiente: Archivos y peticiones externas](../files-and-outgoing-requests/README.es.md)

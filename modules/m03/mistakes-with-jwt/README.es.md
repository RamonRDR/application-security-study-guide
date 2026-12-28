# Errores comunes con JWT

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Encontrar las comprobaciones que faltan al validar un token y decidir cuándo conviene más una sesión

## Prerrequisitos

[Un segundo factor](../a-second-factor/README.es.md). Para repasar las partes de un token, mira [JWT](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m05/jwt/README.es.md).

## Conceptos

La sesión de Stockgate es un valor aleatorio, y todos los hechos quedan en la base de datos. Un JWT hace lo contrario: los hechos, llamados claims, viajan en el token, y una firma demuestra quién los escribió. Un servicio puede comprobarlo sin preguntar a nadie. Esa es su ventaja, y también el origen de sus errores: cada comprobación que el servicio olvida es una comprobación que nadie hace.

Imagina que Nortefrio crea un pequeño servicio de precios. El portal firma un token para cada persona, y el servicio debe hacer cinco preguntas:

1. **¿Qué algoritmo?** Decide el código. La cabecera `alg` la escribió quien envió el token, y `none` es uno de sus valores posibles.
2. **¿La firma es correcta?** Calcúlala de nuevo y compárala con `hmac.compare_digest`, que tarda lo mismo dondequiera que esté la diferencia.
3. **¿Quién lo escribió?** `iss` debe ser el portal.
4. **¿Es para mí?** `aud` debe ser este servicio. Un token para otro servicio es verdadero y está bien firmado, y aun así no es para ti.
5. **¿Sigue siendo válido?** `exp` debe existir y estar en el futuro.

La firma responde solo a la segunda pregunta. La [RFC 8725](https://datatracker.ietf.org/doc/html/rfc8725) reúne estos errores y otros.

## Ejemplos

Stockgate no usa tokens, así que esta lección tiene su propia carpeta. Cópiala, en la carpeta que contiene `application-security-study-guide`:

```bash
cp -r application-security-study-guide/practice/m03/mistakes-with-jwt my-jwt
cd my-jwt
python try_tokens.py
```

El archivo `validator.py` tiene el lector del servicio de precios. Esta es su función importante:

```python
def read_token(token, key, now):
    """Return the claims of the token."""
    head, body, signature = token.split(".")
    header, claims = json.loads(decode(head)), json.loads(decode(body))
    if header["alg"] == "HS256" and signature != sign(f"{head}.{body}", key):
        raise BadToken("wrong signature")
    return claims
```

El programa `try_tokens.py` crea una clave nueva, firma un token bueno para Ana, prepara siete malos y muestra qué hace el lector con cada uno. Antes de mirar el resultado, lee la función otra vez y marca cuáles de las cinco preguntas hace.

## Resultados esperados

```text
good                          accepted as ana
claims changed after signing  refused: wrong signature
algorithm none, no signature  accepted as carla
expired                       accepted as ana
without exp                   accepted as ana
for another service           accepted as ana
from another issuer           accepted as ana
not a token                   internal error: ValueError
```

El lector pasa la prueba en la que casi todos piensan: alguien cambia los claims, y la firma ya no coincide. La tercera línea es la peor. Con `none` en la cabecera, la firma ni siquiera se compara, y cualquiera puede ser Carla sin la clave. Las cuatro siguientes tienen una firma correcta y no deberían aceptarse aquí.

En código real, no escribas esta función. Usa una biblioteca mantenida y dile lo que esperas. En PyJWT, por ejemplo, la llamada recibe `algorithms`, `audience` e `issuer`, y [una opción](https://pyjwt.readthedocs.io/en/stable/api.html) lista los claims que deben existir. La biblioteca hace las comprobaciones que pides, así que todavía necesitas conocer las cinco preguntas.

## Errores comunes

Usar los claims antes de comprobar la firma: hasta entonces, son solo un texto de un visitante. Comprobar `exp` solo cuando existe: un token sin él vive para siempre. Poner datos privados en el token: está codificado, no cifrado, y quien lo tiene puede leerlo. Usar una palabra corta como clave: quien tiene un token puede probar palabras en su propia máquina hasta que la firma coincida, y ningún límite lo ve.

## Seguridad

El programa crea su clave en cada ejecución, y los tokens no valen nada fuera de él. Nunca pegues un token real en un sitio que lo "decodifica": hasta que venza, quien lo tiene puede usarlo.

## Actividad guiada

1. Repara `read_token` en tu `validator.py`. El emisor es `stockgate` y la audiencia es `prices`. Solo se puede aceptar el primer token, y cada uno de los otros debe terminar en `BadToken`, incluido el texto que no es un token. No abras `fixed.py` antes de terminar.
2. Un colega quiere reemplazar las sesiones de Stockgate por un JWT de 8 horas, "porque es más moderno y ahorra una consulta". ¿Qué pasa con cada cosa que construiste en este módulo: el logout, "Log out everywhere", los 30 minutos sin uso y el cambio de contraseña?
3. Elige una sesión o un JWT, y da la razón: (a) una tienda con un servidor y páginas; (b) un portal que llama a cuatro servicios internos en nombre de la persona, y cada uno debe saber quién es; (c) un enlace en un correo que confirma una dirección una vez.

Compara con la [respuesta](../answers/README.es.md#errores-comunes-con-jwt).

## Resumen

Una firma dice que los claims no cambiaron, y nada más. Elige el algoritmo en el código, comprueba el emisor, la audiencia y el vencimiento, y deja que lo haga una biblioteca. Cuando un servidor tiene la base de datos a mano y las personas deben poder salir, una sesión es más simple y más segura.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Un segundo factor](../a-second-factor/README.es.md)

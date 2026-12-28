# M03: Respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Limitar los intentos de contraseña

1. El límite desaparece. El código sigue contando, pero el 401 es un error, así que el portal descarta la cuenta junto con el resto de la petición. Cada intento encuentra la tabla vacía:

```text
E       assert [401, 401, 401, 401, 401, 401] == [401, 401, 401, 401, 401, 429]
```

2. Una solución. Con el código de tu colega falla con `assert 429 == 200`: el atacante le cerró la puerta a la dueña de la cuenta.

```python
def test_an_attacker_does_not_lock_out_the_owner(portal, visitor):
    attacker = TestClient(portal, base_url="http://127.0.0.1", client=("127.0.0.2", 50000))
    for _ in range(6):
        attacker.post("/login", data={"name": "ana", "password": "wrong"})
    assert visitor.post("/login", data={"name": "ana", "password": "ana-practice"}).status_code == 200
```

3. Cinco cada 15 minutos son unos 20 por hora, y 100 direcciones hacen unos 2000. Una contraseña contra 1000 nombres es un intento por nombre, así que el límite no ve nada extraño. Una buena respuesta nombra la medida y su costo. Por ejemplo:

- Un segundo límite, más alto, solo por dirección, como 100 intentos. Una oficina que comparte una dirección puede alcanzarlo.
- Rechazar contraseñas malas conocidas cuando la persona elige una, como en la próxima lección. La lista necesita actualizaciones.
- Una alerta cuando los inicios de sesión rechazados crecen en todo el portal. Alguien tiene que leerla.

[Volver a la lección](../limiting-password-guesses/README.es.md)

## Contraseñas que la gente puede usar

1. El programa muestra:

```text
Tr0ub4dor&3 | The password needs at least 15 characters. A sentence works well
a rainy day in may | None
Password12345678 | This password is one of the first that an attacker tries
abababababababab | This password is one of the first that an attacker tries
ana-stockgate-2026 | This password has only your name, the name of the portal and numbers
stockgate password | None
```

`None` significa que no hay nada mal. La primera tiene todo tipo de símbolos y se rechaza, porque es corta. La tercera está en la lista, sean cuales sean sus mayúsculas. La cuarta usa solo dos caracteres distintos.

2. `stockgate password`. Un atacante de este portal la probaría pronto, y nuestra lista diminuta no la tiene. Un servicio real usa una lista grande de contraseñas filtradas y añade combinaciones de su propio contexto, como el nombre del producto. Ninguna lista está completa, así que el límite de la última lección sigue haciendo falta.

3. Un ejemplo: "Usa al menos 15 caracteres. Una frase funciona bien, y los espacios son bienvenidos. Rechazamos contraseñas comunes o que ya se filtraron. Puedes usar un gestor de contraseñas. Solo te pediremos cambiarla si descubrimos que se expuso." Una buena respuesta tiene:

- Un mínimo mayor y un máximo mucho mayor. El límite de 16 impide frases y gestores.
- Ningún símbolo obligatorio, porque lleva a los mismos trucos.
- Ningún calendario, y un motivo claro que sí causa el cambio.
- Pegar permitido. Prohibirlo castiga a quien usa un gestor y no detiene a ningún atacante.

[Volver a la lección](../passwords-people-can-use/README.es.md)

## Identificadores de sesión

1. El primero: sí, el nombre y el día son fáciles de saber. El segundo: sí, un hash oculta un valor, pero cualquiera calcula el hash de `carla`. El tercero: sí, con un bucle. Un millón es poco para un programa y, con muchas sesiones abiertas, algún intento acierta mucho antes. El cuarto: no. No hay mejor manera que probar todos los valores, y no se acaban.

2. Una solución:

```python
def test_a_new_login_ends_the_old_session(portal, log_in):
    ana = log_in("ana")
    old = ana.cookies["stockgate_session"]
    ana.post("/login", data={"name": "ana", "password": "ana-practice"})
    assert ana.cookies["stockgate_session"] != old
    assert with_cookie(portal, old).get("/profile").status_code == 401
```

3. Falla la última línea, con `assert 200 == 401`. El identificador es nuevo, pero la sesión anterior sigue abierta en el servidor. Si alguien la hubiera copiado, un nuevo inicio de sesión de Ana no sacaría a esa persona.

[Volver a la lección](../session-identifiers/README.es.md)

## Proteger la cookie de sesión

1. (a) `HttpOnly`. (b) `Secure`: la primera petición puede ir sin cifrado, pero va sin la cookie. (c) `SameSite=Lax`, porque el formulario es un POST desde otro sitio. M05 añade una segunda defensa. (d) Ninguno. Aquí ayuda el hash de la última lección. (e) Ninguno. El script está dentro del portal, así que el navegador envía la cookie como siempre. La corrección está en la página, en M05.

2. La contraseña es correcta, y la página siguiente responde `Log in first`. El navegador rechazó la cookie sin ningún mensaje en la página, porque el nombre empieza con `__Host-` y falta `Secure`. Lo vimos en Chromium 159: ninguna cookie, y 401. Con `STOCKGATE_HTTPS=1`, el mismo navegador la acepta en la dirección local.

3. Una buena línea, con un valor inventado:

```text
Set-Cookie: __Host-session=EXAMPLE; Path=/; Secure; HttpOnly; SameSite=Strict
```

`__Host-` exige `Secure`, `Path=/` y ningún `Domain`. `HttpOnly` cierra la cookie a los scripts. `Strict` no envía la cookie ni cuando la persona sigue un enlace de otro sitio: el banco parece sin sesión al principio, y aquí ese costo es aceptable. Para Stockgate, `Lax` es mejor, porque la gente abre pedidos desde enlaces de su correo.

[Volver a la lección](../protecting-the-session-cookie/README.es.md)

## Terminar una sesión

1. Son 24 peticiones. Las primeras 23 funcionan, porque cada una renueva `seen`, y la última llega exactamente 8 horas después del inicio de sesión:

```python
def test_a_busy_session_also_ends(log_in, moving):
    ana = log_in("ana")
    answers = []
    for _ in range(24):
        moving.time += 20 * 60
        answers.append(ana.get("/orders").status_code)
    assert answers == [200] * 23 + [401]
```

2. Ana, en los dos lugares. Bruno sigue trabajando, y la prueba debe decirlo: una función que borra todas las sesiones del portal pasaría sin la última línea.

```python
def test_logout_everywhere_ends_only_the_sessions_of_the_person(log_in):
    computer, phone, bruno = log_in("ana"), log_in("ana"), log_in("bruno")
    computer.post("/logout/everywhere")
    assert phone.get("/orders").status_code == 401
    assert bruno.get("/orders").status_code == 200
```

3. Recibe 401. Una petición que termina en error no guarda nada, así que el 404 descarta el nuevo valor de `seen`, y la tercera vez ya pasaron 30 minutos desde el inicio de sesión. Lo ejecutamos: 404, 404, 401. El error queda del lado seguro, porque una sesión termina antes y ninguna vive más. Aun así conviene saberlo, antes de que alguien informe que el portal "me saca sin motivo".

[Volver a la lección](../ending-a-session/README.es.md)

## Recuperación segura de contraseña

1. Una solución. La tercera prueba compara las listas completas, así que el límite también debe tratar los dos nombres de la misma manera:

```python
def test_the_code_works_once(visitor, log_in):
    code = ask_for_a_code(visitor, log_in("ana"))
    assert change(visitor, code) == 200
    assert change(visitor, code) == 400


def test_a_weak_password_does_not_waste_the_code(visitor, log_in):
    code = ask_for_a_code(visitor, log_in("ana"))
    assert change(visitor, code, "short") == 422
    assert change(visitor, code) == 200


def test_every_name_receives_the_same_answers(visitor):
    for name in ("ana", "nobody"):
        assert [visitor.post("/forgot", data={"name": name}).status_code for _ in range(6)] == [200] * 5 + [429]
```

2. Un ejemplo de revisión:

- La respuesta distinta le dice a cualquiera qué correos tienen cuenta. Esa lista sirve para intentos y para mensajes falsos.
- Seis dígitos son un millón de valores. Sin límite de intentos, un programa los recorre todos en las 24 horas.
- Las 24 horas también dan tiempo a quien encuentre el mensaje después.
- Quien lee el registro puede cambiar la contraseña de cualquier persona que acabe de pedir un código.
- Entrar de inmediato evita el segundo factor, si el servicio tiene uno.
- Mantener las sesiones deja al atacante dentro después de que la persona cambió la contraseña.

El diseño tampoco dice que el código sirve una sola vez, ni que se avisa a la persona. Una buena respuesta tiene cinco problemas o más y, para cada uno, una acción de alguien, no solo "es inseguro".

3. El tamaño del código hace el trabajo. Nadie recorre 256 bits aleatorios en 15 minutos, ni en ningún tiempo, así que un límite no añadiría nada contra los intentos. Un código de seis dígitos es más fácil de escribir y paga por ello: necesita pocos intentos, vida corta y un código nuevo después de algunos errores.

[Volver a la lección](../safe-password-reset/README.es.md)

## Un segundo factor

1. (a) Se detiene: falta el código. (b) Se detiene: el paso ya se usó, y `last_step` lo rechaza. Si el atacante es más rápido que Ana, pasa, y es el inicio de sesión de ella el que falla. (c) Pasa. El código es nuevo y correcto, y el portal no puede ver quién lo escribió primero. (d) Pasa. El inicio de sesión ya ocurrió. Los límites de tiempo y "Log out everywhere" reducen el daño. (e) Se detiene en el inicio de sesión. La recuperación cambia la contraseña y no desactiva el segundo factor, así que el código sigue siendo necesario.

2. Nada: el portal no tiene recuperación, y Ana se queda fuera. En la práctica borras la carpeta `data`. Un servicio real necesita un camino antes de ofrecer el segundo factor. Dos ejemplos:

- Códigos de recuperación, mostrados una vez al activar el factor, aleatorios, guardados como hash, cada uno de un solo uso. El atacante los buscaría en fotos y archivos, o los pediría en una página falsa.
- Ayuda de alguien de los empleados, que confirma la identidad por un canal conocido y deja un registro. El atacante llamaría fingiendo ser Ana con prisa.

Una buena respuesta tiene dos caminos que no dependen del teléfono perdido, y no elige "desactivarlo solo con la contraseña", que vuelve inútil el segundo factor.

3. `test_the_data_of_another_stage_is_refused`. No es un fallo. La etapa escribe un número en el archivo de la base de datos y se niega a iniciar con tablas viejas, para que nadie olvide borrar la carpeta `data`. Tú lo hiciste a mano. Copia la idea de `prepare`, en `stockgate/0.3/app/database.py`, o borra la prueba. Si comparas las carpetas, también verás dos fallos de M00 abiertos en la etapa y cerrados en tu portal: las etapas los corrigen en M04.

[Volver a la lección](../a-second-factor/README.es.md)

## Errores comunes con JWT

1. Una solución, que también está en `fixed.py`, con `ISSUER = "stockgate"` y `AUDIENCE = "prices"` encima. `python try_tokens.py fixed` la ejecuta:

```python
def read_token(token, key, now):
    """Return the claims of a token that this service may trust."""
    try:
        head, body, signature = token.split(".")
        # The code chooses the algorithm. The token only has to agree.
        if json.loads(decode(head))["alg"] != "HS256":
            raise BadToken("another algorithm")
        if not hmac.compare_digest(sign(f"{head}.{body}", key).encode(), signature.encode()):
            raise BadToken("wrong signature")
        claims = json.loads(decode(body))
        if claims["iss"] != ISSUER or claims["aud"] != AUDIENCE:
            raise BadToken("not from the portal or not for this service")
        if claims["exp"] <= now:
            raise BadToken("expired")
    except (ValueError, KeyError, TypeError) as error:
        raise BadToken("not a complete token") from error
    return claims
```

```text
good                          accepted as ana
claims changed after signing  refused: wrong signature
algorithm none, no signature  refused: another algorithm
expired                       refused: expired
without exp                   refused: not a complete token
for another service           refused: not from the portal or not for this service
from another issuer           refused: not from the portal or not for this service
not a token                   refused: not a complete token
```

Tus textos pueden ser distintos. Una buena solución rechaza `none` porque no es `HS256`, y no porque reconoce la palabra: `None` o `HS1` también deben fallar. Además exige `exp`, en vez de comprobarlo solo cuando está.

2. El servidor no tiene nada que borrar, así que se pierden las cuatro:

- El logout vuelve al fallo del comienzo: el navegador olvida, y una copia funciona hasta 8 horas.
- "Log out everywhere" y el cambio de contraseña no alcanzan a los tokens ya entregados.
- Los 30 minutos sin uso necesitan que alguien recuerde el último uso, o un token nuevo en cada petición.

Una lista de tokens cancelados lo resolvería, con una consulta en cada petición. Eso es otra vez una sesión, con más piezas. La consulta que tu colega quiere ahorrar encuentra una fila por su clave.

3. (a) Una sesión: un servidor, una base de datos y personas que salen. (b) Un JWT puede ser bueno aquí: cada servicio lo comprueba solo. Dale una vida de pocos minutos y un `aud` para cada servicio, y mantén la sesión entre el navegador y el portal. (c) Ninguno. Es el código de la lección de recuperación: aleatorio, guardado como hash, con vencimiento y un solo uso. Un JWT solo no puede saber que ya se usó.

[Volver a la lección](../mistakes-with-jwt/README.es.md)

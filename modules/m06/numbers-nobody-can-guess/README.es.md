# Números que nadie adivina

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Diferenciar un número aleatorio para un juego de uno para un secreto

## Prerrequisitos

[Actualizar contraseñas guardadas](../upgrading-stored-passwords/README.es.md).

## Conceptos

`uq64lIdjEkmG0oVa8KtP` parece imposible de adivinar. Se hizo con el módulo `random` y la hora del reloj, y un programa lo encuentra otra vez en menos de un segundo. El aspecto de un código no dice nada. Lo que importa es cuántos valores distintos podría haber sido.

Un generador como `random` parte de un número, la semilla, y calcula todos los demás a partir de él. La misma semilla da la misma secuencia. Esto es útil en un juego o en una simulación, porque se puede repetir. Para un secreto, significa que quien encuentra la semilla tiene todos los códigos. Sin una semilla, Python toma una del sistema operativo, pero quien ve suficientes números todavía puede calcular los siguientes. La [documentación](https://docs.python.org/library/secrets.html) dice que `random` es para modelado y simulación, y `secrets` para seguridad.

Contamos los valores posibles en bits. Cada bit duplica la cantidad:

| Valor | Bits que un atacante no conoce |
|---|---|
| Un código hecho a partir del segundo, en la última hora | Unos 12 |
| Seis dígitos aleatorios | Unos 20 |
| UUID versión 7 | Como máximo 74. El resto es la hora |
| UUID versión 4 | Como máximo 122 |
| `secrets.token_urlsafe(32)` | 256 |

Un UUID se hace para ser único, que es otro trabajo. La versión 1 tiene la hora y, por lo general, una dirección del equipo. La [RFC 9562](https://datatracker.ietf.org/doc/html/rfc9562) dice que un UUID no debe ser lo que da acceso. Úsalo para dar nombre a un pedido, y usa `secrets` para abrir una puerta.

## Ejemplos

El script `practice/m06/numbers-nobody-can-guess/find_moment.py` hace un código propio en un segundo oculto de la última hora y después lo busca:

```python
def code_from_clock(moment):
    """It looks random: 20 letters and digits. The clock decides all of them."""
    generator = random.Random(moment)
    return "".join(generator.choice(LETTERS) for _ in range(20))


def find_moment(code, latest, seconds):
    """Try each second, from the latest one to the past. Return it, or None."""
    for moment in range(latest, latest - seconds, -1):
        if code_from_clock(moment) == code:
            return moment
    return None
```

```bash
python ../application-security-study-guide/practice/m06/numbers-nobody-can-guess/find_moment.py
```

Después, mira dos UUID de la versión 1, hechos uno después del otro. El número del equipo es inventado aquí:

```bash
python -c "import uuid; [print(uuid.uuid1(node=0x020000000001)) for _ in range(2)]"
```

## Resultados esperados

Una ejecución. Los valores cambian cada vez:

```text
random and the clock  uq64lIdjEkmG0oVa8KtP  found, made 549 seconds ago, after 0.01 s
secrets               JCub2ZlkgVeFtWt2zKRx  not found, after 0.04 s
```

Los dos códigos tienen 20 caracteres y parecen iguales. Una hora tiene solo 3600 segundos, así que el primero tenía 3600 valores posibles. Y estos son los dos UUID:

```text
2e53aca1-02de-11f2-82fc-020000000001
2e53e756-02de-11f2-ac11-020000000001
```

Solo cambió el principio, por un paso pequeño del reloj.

## Errores comunes

Alargar el código con `random`: 200 letras de la misma semilla siguen siendo 3600 valores. Calcular el SHA-256 de la hora: cualquiera también lo calcula. Mezclar la hora con el nombre de la persona: el nombre es conocido. Cortar `token_urlsafe(32)` a 6 caracteres porque es "demasiado largo": quedan 36 bits. Usar `random` en una prueba, o para elegir un color: está bien, y cambiarlo no gana nada.

## Seguridad

El programa encuentra solo el código que él mismo hizo. No intentes encontrar los códigos de un servicio real, ni de tu propia cuenta: probar valores en su formulario es un ataque contra él. En un servicio de tu equipo, lee el código que crea el valor.

## Actividad guiada

1. Di si `random` basta o si necesitas `secrets`: (a) el código de una invitación al portal; (b) el orden de las preguntas en un cuestionario interno; (c) precios para una prueba; (d) el nombre de un enlace público que muestra un pedido sin iniciar sesión; (e) la espera, entre 1 y 3 segundos, antes de que un programa lo intente de nuevo.
2. "Entonces uso el reloj en milisegundos." A partir del tiempo de tu ejecución, estima cuánto necesita el programa para probar una hora entera de milisegundos. ¿Cuántos bits son? ¿Y si el atacante sabe el minuto del código, porque llegó en un correo?
3. Escribe `invitation_code()`: ocho caracteres que una persona lee en papel y teclea, sin `0`, `O`, `1`, `I` ni `L`. ¿Cuántos bits tiene, y qué más necesita el formulario?

Compara con la [respuesta](../answers/README.es.md#números-que-nadie-adivina).

## Resumen

Cuenta cuántos valores eran posibles y no mires el aspecto. Si alguien gana acceso al adivinarlo, tómalo de `secrets`, con 256 bits cuando lo lleva un programa. Un código más corto necesita un límite de intentos. Un UUID da un nombre, no un permiso.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Actualizar contraseñas guardadas](../upgrading-stored-passwords/README.es.md) · [Siguiente: Comprobar el otro lado](../checking-the-other-side/README.es.md)

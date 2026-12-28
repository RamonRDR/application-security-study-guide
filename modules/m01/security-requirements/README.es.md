# Requisitos de seguridad

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Convertir una amenaza en un requisito que una prueba pueda comprobar

## Prerrequisitos

[Ordenar por riesgo](../ordering-by-risk/README.es.md) y la forma de escribir una prueba de [Tu primera prueba de seguridad](../../m00/your-first-security-test/README.es.md).

## Conceptos

Una amenaza dice qué podría hacer alguien. El equipo también necesita saber cuándo está terminado el trabajo. Un requisito es la frase que lo dice, y tiene cuatro partes:

1. **Quién:** un proveedor
2. **Acción:** que abre el pedido de otra empresa
3. **Respuesta:** recibe 404,
4. **Efecto:** y la página no muestra el artículo ni el precio.

Compara con "el acceso a los pedidos debe ser seguro". Dos personas lo leen e imaginan dos sistemas, y ninguna prueba puede decir que es falso. Si no puedes imaginar la prueba, la frase es un deseo.

Di qué debe ser cierto, y no cómo hacerlo. "`find_order` debe comparar la empresa" ata al equipo a una función. La regla sobre el proveedor sigue siendo válida cuando esa función ya no exista. Y escribe también el otro lado: "los empleados abren el pedido de cualquier empresa". Sin eso, un portal que rechaza a todos cumple el requisito.

Algunos requisitos no caben en una prueba. "La clave del feed cambia cuando alguien deja el equipo" lo comprueba una persona, con una fecha en una lista. Sigue siendo un buen requisito, porque alguien puede decir sí o no.

## Ejemplos

Esta es T4 como prueba, en un archivo nuevo, `tests/test_requirements.py`:

```python
def test_a_supplier_does_not_open_the_order_of_a_competitor(log_in):
    answer = log_in("ana").get("/orders/3")
    assert answer.status_code == 404
    assert "Wooden pallets" not in answer.text
```

¿Por qué 404 y no 403? Un 403 le diría a Ana que el pedido 3 existe. Aquí la respuesta es la misma que para un pedido que no existe. El equipo elige, y el requisito registra la elección.

Ejecútala y mira cómo falla. No vas a corregir este fallo ahora, porque es el tema de M04, y una prueba que se queda en rojo esconde el siguiente problema. Así que cambia el archivo y marca la prueba como un fallo esperado, con el número de la amenaza:

```python
import pytest


@pytest.mark.xfail(strict=True, reason="T4, waits for M04")
def test_a_supplier_does_not_open_the_order_of_a_competitor(log_in):
    answer = log_in("ana").get("/orders/3")
    assert answer.status_code == 404
    assert "Wooden pallets" not in answer.text
```

```bash
python -m pytest -q -rx tests/test_requirements.py
```

## Resultados esperados

Sin la marca, la prueba demuestra la amenaza (la salida está resumida):

```text
>       assert answer.status_code == 404
E       assert 200 == 404
E        +  where 200 = <Response [200 OK]>.status_code
1 failed in 0.08s
```

Con la marca, el requisito queda en una lista de trabajo pendiente, y la suite sigue en verde (también resumida):

```text
XFAIL tests/test_requirements.py::test_a_supplier_does_not_open_the_order_of_a_competitor - T4, waits for M04
1 xfailed in 0.09s
```

La palabra `strict` importa. Cuando alguien corrija el portal, la prueba pasa, y [pytest lo muestra como un fallo](https://docs.pytest.org/en/stable/how-to/skipping.html), porque la marca dejó de ser cierta:

```text
[XPASS(strict)] T4, waits for M04
```

Entonces borras la marca, y la prueba pasa a ser una común, que protege la corrección.

## Errores comunes

Marcar una prueba antes de verla fallar: `xfail` también esconde una dirección equivocada o un error de escritura en la prueba. "Debe seguir las mejores prácticas": ¿cuáles, y quién lo comprueba? Poner tres reglas en una frase: cuando la prueba falla, nadie sabe cuál. Inventar un límite, como 5 MB, y presentarlo como una ley: escribe que lo eligió el equipo y por qué.

## Seguridad

Una lista de requisitos que esperan es una lista de puertas abiertas. En un proyecto real, guárdala en un lugar privado, con una fecha para cada línea. En un repositorio público, una prueba con el motivo "cualquiera puede ser empleado" se lo cuenta a todos antes de que lo corrijas.

## Actividad guiada

1. Añade la sección `## Requirements`. Escribe uno para cada una de las amenazas T1, T5, T7 y T9, con las cuatro partes y el número de la amenaza.
2. Convierte T5 en una prueba en `tests/test_requirements.py`. Mírala fallar, lee el motivo y solo entonces márcala. La página "Profile" muestra el nombre, la empresa y el rol.
3. Para los otros tres, escribe solo el nombre de la prueba, como una frase completa.
4. Repara este requisito: "El sistema debe proteger las contraseñas contra hackers con seguridad fuerte".

Compara con la [respuesta](../answers/README.es.md#requisitos-de-seguridad).

## Resumen

Un requisito dice quién, hace qué, recibe qué respuesta y con qué efecto, y no dice cómo construirlo. Si nadie puede decir "esto es falso", reescríbelo. Un fallo esperado y estricto mantiene visibles los que están pendientes y avisa cuando uno se cumple.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Ordenar por riesgo](../ordering-by-risk/README.es.md) · [Siguiente: Mantener el modelo al día](../keeping-the-model-alive/README.es.md)

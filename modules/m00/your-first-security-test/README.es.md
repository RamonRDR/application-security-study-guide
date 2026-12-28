# Tu primera prueba de seguridad

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Escribir una prueba que falla mientras el fallo está abierto y pasa cuando se corrige

## Prerrequisitos

[Seguir una petición](../following-a-request/README.es.md). Las pruebas usan pytest y sus fixtures; para repasar, consulta [fixtures](https://github.com/RamonRDR/software-testing-study-guide/blob/v1.0.0/modules/m03/first-fixture/README.es.md).

## Conceptos

Una prueba de seguridad envía una petición que no debería funcionar y comprueba que no funcionó. Se escribe a partir de la regla, no del ataque: "un proveedor no puede abrir la página de los empleados". Mientras el fallo está abierto, la prueba falla. Cuando se corrige, pasa y se queda en el proyecto para avisar si el fallo vuelve.

El primer fallo de la prueba es la demostración, así que lee por qué falló. Una prueba puede quedar en verde, o en rojo, por un motivo que no tiene relación con el fallo. Tres hábitos lo evitan:

- Usa a la persona correcta: alguien que inició sesión y no tiene el permiso.
- Espera una respuesta exacta, como 403, y no "cualquier cosa menos 200".
- Comprueba también el efecto: el secreto no está en la respuesta, o el dato no cambió.

## Ejemplos

La fixture `log_in`, en `tests/conftest.py`, crea un portal con datos nuevos y devuelve un cliente que ya inició sesión. Crea el archivo `tests/test_security.py`:

```python
def test_the_staff_page_is_closed_to_suppliers(log_in):
    answer = log_in("ana").get("/staff/people")
    assert answer.status_code == 403
    assert "555-0100" not in answer.text
```

```bash
python -m pytest -q tests/test_security.py
```

El número `555-0100` es el teléfono de Carla. Ahora compara con esta otra prueba, que parece igual:

```python
def test_the_staff_page_is_closed(visitor):
    assert visitor.get("/staff/people").status_code != 200
```

## Resultados esperados

La primera prueba falla, y el motivo es el fallo: el portal le entregó la página a Ana.

```text
>       assert answer.status_code == 403
E       assert 200 == 403
E        +  where 200 = <Response [200 OK]>.status_code
```

La segunda prueba pasa, con el fallo totalmente abierto. `visitor` no inició sesión, así que el portal responde 401, que es distinto de 200. La prueba demuestra que un desconocido no entra, y su nombre promete mucho más.

## Errores comunes

Escribir una prueba que espera el fallo, como `assert answer.status_code == 200`: se pone en rojo el día en que corriges el portal. Probar solo con un desconocido: la mayoría de los fallos de permiso necesitan a alguien que está dentro. Ver rojo y seguir sin leer: una dirección equivocada da 404, que también es distinto de 403.

## Seguridad

Estas pruebas crean un portal en la memoria de la prueba, con una carpeta temporal. No tocan tu carpeta `data` ni abren un puerto. Nunca escribas en una prueba la dirección de un sistema que no es tuyo: las pruebas se ejecutan muchas veces, y también en los equipos de otras personas.

## Actividad guiada

La regla: "el precio de un pedido solo puede cambiar mientras el pedido está abierto". El pedido 1 es de Serra Azul, cuesta 12000 centavos y ya fue aprobado. El formulario envía el campo `price` a `/orders/1/price`.

1. Antes de escribir, elige el estado que el portal debería responder y di por qué.
2. Añade a `tests/test_security.py` una prueba que compruebe el estado y el efecto. Para enviar un formulario, usa `ana.post(address, data={"price": "99000"})`.
3. Ejecútala y copia la línea que demuestra el fallo.

Deja las dos pruebas fallando. La próxima lección corrige el portal. Compara con la [respuesta](../answers/README.es.md#tu-primera-prueba-de-seguridad).

## Resumen

Escribe la regla como una prueba, con una persona que está dentro y no tiene permiso, un estado exacto y un efecto. Mírala fallar y lee el motivo. Solo entonces tienes una demostración.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Seguir una petición](../following-a-request/README.es.md) · [Siguiente: Demostrar, corregir y comprobar](../prove-fix-and-check/README.es.md)

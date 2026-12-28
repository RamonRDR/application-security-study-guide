# Demostrar, corregir y comprobar

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Demostrar un fallo, corregir su causa y comprobar que el portal sigue funcionando

## Prerrequisitos

[Tu primera prueba de seguridad](../your-first-security-test/README.es.md), con sus dos pruebas fallando en `tests/test_security.py`.

## Conceptos

Toda la guía usa un ciclo. Ya hiciste el primer paso:

1. **Demostrar.** Una prueba falla porque el fallo está abierto.
2. **Corregir la causa.** Pregunta por qué el ataque fue posible y cambia eso. Una corrección que reconoce un ataque deja la puerta abierta para el siguiente.
3. **Comprobar.** El ataque dejó de funcionar, y todos los demás siguen trabajando. Un portal que lo rechaza todo resiste cualquier ataque y no sirve para nada.

Para el tercer paso tienes dos herramientas. Tus pruebas miran desde dentro. El verificador de la guía mira desde fuera: inicia una copia nueva de tu portal, la ataca y después la usa de 13 formas normales. Dice qué está mal, no cómo corregirlo.

## Ejemplos

En la carpeta `my-stockgate`, con el entorno activo, pregunta al verificador por la página de los empleados:

```bash
python ../application-security-study-guide/practice/check.py staff-page-open-to-suppliers
```

¿Por qué fue posible el ataque? La plantilla oculta el enlace a los proveedores, y la función nunca pregunta quién es la persona. La causa es la pregunta que falta, así que la corrección va en la función. En `app/people.py`, importa `HTTPException`:

```python
from fastapi import APIRouter, HTTPException, Request
```

Después pon la pregunta en el lugar del comentario `PLANTED FLAW: staff-page-open-to-suppliers`:

```python
    if person["role"] != "staff":
        raise HTTPException(403, "Only the staff")
```

Ejecuta de nuevo la prueba de la última lección y el verificador:

```bash
python -m pytest -q tests/test_security.py -k staff
python ../application-security-study-guide/practice/check.py staff-page-open-to-suppliers
```

## Resultados esperados

Antes de la corrección, el verificador muestra:

```text
problem: staff-page-open-to-suppliers: the attack still works
1 flaw(s) attacked, 13 normal use(s): 1 problem(s).
```

Después de ella, la prueba pasa, y el verificador muestra:

```text
1 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

Mira lo que dice sobre tres correcciones que parecen razonables y están mal:

| Corrección equivocada | El verificador |
|---|---|
| Rechazar a la persona de tu prueba: `if person["name"] == "ana"` | `the attack still works`, porque Bruno entra |
| Cerrar la página para todos | `this no longer works: the staff reads the phone of each person` |
| Olvidar importar `HTTPException` | `the attack caused an internal error: GET /staff/people` |

La última merece atención. Los datos no se filtraron, pero solo porque el código se rompió. Una defensa que funciona por accidente desaparece por accidente.

## Errores comunes

Corregir antes de demostrar: no sabes si cerraste algo. Cambiar la prueba hasta que pase: decide la regla, no el código. Leer "0 problem(s)" como "el portal es seguro": significa que estos ataques y estos usos dieron el resultado esperado, y nada más. La actividad muestra una corrección equivocada que el verificador acepta.

## Seguridad

El verificador ejecuta tu código, en `127.0.0.1` y con datos temporales, así que úsalo solo con código que escribiste o leíste. No cambies sus archivos para atacar otra dirección.

## Actividad guiada

Ahora haz el ciclo por tu cuenta, con `price-changed-after-the-approval`. Tu prueba de la última lección ya es la demostración.

1. Corrige la causa en `change_price`, en `app/orders.py`. La función `find_order` devuelve el pedido, con su `status`. Ejecuta todas las pruebas y el verificador.
2. Un colega lo corrigió con `if order["status"] == "approved":`. El verificador no encuentra ningún problema. ¿Qué pedido todavía puede cambiar de precio? Mira los valores de `status` en `app/partners.py`.
3. Escribe la prueba que detecta la corrección de tu colega. El transportista cambia un estado con `visitor.post("/webhooks/deliveries", json={"order": 1, "status": "sent"})`.

Compara con la [respuesta](../answers/README.es.md#demostrar-corregir-y-comprobar). Guarda `my-stockgate`: los próximos módulos continúan a partir de ella.

## Resumen

Demuestra con una prueba que falla, corrige la causa y comprueba los dos lados: el ataque dejó de funcionar, y las personas siguen trabajando. Prefiere una regla que dice qué está permitido a una lista de lo prohibido. Un verificador encuentra lo que conoce, así que tus pruebas siguen importando.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Tu primera prueba de seguridad](../your-first-security-test/README.es.md)

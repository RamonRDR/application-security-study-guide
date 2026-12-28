# El portal Stockgate

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Orientarte en las etapas de Stockgate y en su lista de fallos plantados

## Prerrequisitos

[Permiso y límites](../permission-and-limits/README.es.md) y los archivos de esta guía en tu equipo: `git clone https://github.com/RamonRDR/application-security-study-guide.git`. En esta lección solo los vas a leer.

## Conceptos

Nortefrio es una empresa ficticia que compra a muchos proveedores. Su portal, Stockgate, permite que cada proveedor vea sus pedidos, comente, cambie un precio y envíe documentos. Los empleados lo ven todo. Recibiste este portal de un equipo que ya no existe, y funciona. También tiene 22 fallos, plantados a propósito.

| Persona | Empresa | Rol |
|---|---|---|
| `carla` | Nortefrio | `staff` |
| `ana` | Serra Azul | `supplier` |
| `bruno` | Vale Verde | `supplier` |

Ana y Bruno compiten entre sí. La mayoría de los ataques de esta guía son uno de ellos intentando ver o cambiar lo que es del otro. Cada contraseña es el nombre seguido de `-practice`.

La carpeta `stockgate` tiene cuatro cosas que conocer:

- **Etapas:** la `0.1` tiene todos los fallos abiertos. Los próximos módulos añaden etapas, hasta la 1.0, y cada una es una copia completa con más fallos corregidos. Una etapa es la solución de su módulo y el comienzo del siguiente.
- **Lista:** [`flaws.json`](../../../stockgate/flaws.json) da a cada fallo un ID, el módulo que lo enseña, la etapa que lo corrige y su categoría en el [OWASP Top 10 de 2025](https://owasp.org/Top10/2025/), una lista pública de riesgos comunes de aplicaciones web.
- **Marcas:** en el código, un comentario `PLANTED FLAW:` con el ID muestra dónde está cada fallo.
- **Ataques:** `attacks.py` tiene un ataque pequeño para cada fallo. Lee uno solo después de intentar el tuyo.

## Ejemplos

Esta es una línea de `flaws.json`:

```json
{"id": "order-of-another-company", "module": "M04", "fixedIn": "0.4", "owasp": "A01:2025"}
```

Y esta es la marca en `stockgate/0.1/app/orders.py`:

```python
def find_order(db: sqlite3.Connection, order_id: int, person: sqlite3.Row) -> sqlite3.Row:
    order = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if order is None:
        raise HTTPException(404, "No such order")
    # PLANTED FLAW: order-of-another-company (it never compares the order with the person)
    return order
```

## Resultados esperados

Juntas dicen: cualquier persona que inicie sesión puede abrir cualquier pedido, porque la función nunca usa `person`. El módulo M04 lo enseña, y la etapa 0.4 lo corrige. La categoría A01 es Broken Access Control, control de acceso roto. En la 0.4 la marca ya no existirá, y el mismo ataque debe fallar.

## Errores comunes

Leer las 22 marcas en un día y corregirlas todas: cada módulo explica una causa, y la corrección sin la causa no te ayuda en otro sistema. Creer que la lista está completa: tiene los fallos que nosotros plantamos. Si encuentras otro, [SECURITY.md](../../../docs/localized/SECURITY.es.md) dice cómo avisarnos.

## Seguridad

Nunca pongas Stockgate en un servidor, ni siquiera "por cinco minutos". Todas las etapas rechazan peticiones que no vienen de tu propio equipo, y los fallos que podrían alcanzar el resto del equipo están limitados: las plantillas se ejecutan en un entorno cerrado, y una subida nunca sale de su carpeta. Son protecciones de la práctica, no un motivo para publicarlo.

## Actividad guiada

Usa solo `stockgate/flaws.json` y la carpeta `stockgate/0.1`.

1. ¿Qué módulo enseña más fallos, y qué etapa corrige más?
2. ¿En qué archivo y función está `price-changed-after-the-approval`? Di en una frase qué no comprueba la función.
3. Una marca no está en un archivo `.py`. ¿Cuál es, y por qué está ahí?
4. Una categoría de A01 a A10 no tiene fallo plantado. ¿Cuál? Busca su nombre en la lista de OWASP y piensa en un motivo.

Compara con la [respuesta](../answers/README.es.md#el-portal-stockgate).

## Resumen

Stockgate funciona y tiene 22 fallos conocidos. La lista dice cuáles son, las marcas dicen dónde están, los ataques los demuestran, y cada etapa tiene menos. Tres personas bastan para probarlos: una empleada y dos proveedores que compiten.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Permiso y límites](../permission-and-limits/README.es.md) · [Siguiente: Preparar el entorno](../preparing-the-environment/README.es.md)

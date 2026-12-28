# M01: Respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Qué vale la pena proteger

1. El archivo tiene el título, la versión y la primera sección. La versión importa: un modelo describe un sistema en una fecha.
2. Una tabla posible, después de las dos filas de la lección:

| Activo | Leer | Cambiar | Detener |
|---|---|---|---|
| Documentos de un pedido | Un competidor lee una factura o un contrato | **Nortefrio sigue una factura falsa** | El proveedor envía el archivo otra vez |
| Nombres y teléfonos de las personas | **Desconocidos llaman o engañan a Ana, y ella no eligió quedar expuesta** | Los empleados llaman a un número equivocado | Pequeño |
| Contraseñas, sesiones y códigos de recuperación | **Alguien actúa como otra persona, así que también se pierden todas las demás filas de la tabla** | El dueño no puede entrar | Nadie puede iniciar sesión |
| El portal disponible | No se aplica | No se aplica | **Los proveedores no pueden enviar documentos, y las entregas se retrasan** |
| Verdad de los avisos de entrega | Poco | **Un pedido parece entregado y se paga, y no llegó nada** | Los empleados llaman al transportista |

Los dos últimos no están en una tabla de la base de datos: uno es una función que debe funcionar, y el otro es una creencia sobre la palabra `delivered`. En las dos filas de la lección, la peor celda es "leer" para los precios y "cambiar" para la aprobación.

3. Una buena elección es "contraseñas, sesiones y códigos de recuperación", porque quien los tiene recibe todo lo que la persona puede hacer. Otra elección también sirve cuando el motivo está en la tabla.

Tu tabla está bien cuando:

- cada fila nombra algo del negocio, y no una máquina;
- cada celda dice quién sale perjudicado y cómo, o dice que la pérdida es pequeña;
- los datos personales y la disponibilidad del portal están en ella;
- ningún número fue inventado.

[Volver a la lección](../what-is-worth-protecting/README.es.md)

## Quién atacaría

1. Una versión posible:

| Atacante | Quiere | Ya puede | Desiste cuando |
|---|---|---|---|
| Un exempleado | Venganza, o algo que ofrecer a su nuevo empleador | Iniciar sesión, si nadie cerró la cuenta. Usar la clave del feed, que está escrita en el código y conocen todos los que lo leyeron | La cuenta y la clave cambian el día de su salida |
| Un empleado curioso | Saber algo sobre una persona o empresa, sin un plan | Ver todos los pedidos, documentos y teléfonos, porque el trabajo lo necesita | Alguien podría preguntar "¿por qué abriste esto?" |
| Un socio invadido | El atacante quiere lo que el socio alcanza | Contabilidad: leer todos los pedidos con su clave. Transportista: cambiar el estado de cualquier pedido | El socio alcanza solo un poco |

¿Buscaste una página que cierre una cuenta? El portal no tiene ninguna. Solo alguien con acceso a la base de datos puede hacerlo, y ese hecho pertenece al modelo.

2. El segundo paso:

- Ayuda contra el desconocido: una contraseña adivinada ya no basta.
- No ayuda contra el proveedor ni contra el empleado curioso. Ellos entran con su propio teléfono.
- No detiene al exempleado, que todavía tiene el teléfono y la clave. Solo ayuda si esa persona conoce la contraseña de un colega.
- No afecta al socio. Un sistema llama al portal sin pasar por esa página.

Ayuda claramente contra uno de cinco. La mejora todavía puede ser buena, pero ahora el colega sabe qué no resuelve.

3. Por ejemplo: "Alguien que puede entrar en la sala del servidor y llevarse el disco. La empresa que nos alquila la máquina cuida del edificio, y revisaremos esto si cambiamos de empresa."

Una buena tabla tiene al menos una persona que ya está adentro, un "ya puede" que puedas señalar en el portal y ninguna fila que serviría para cualquier sistema del mundo.

[Volver a la lección](../who-would-attack/README.es.md)

## Dibujar el flujo de datos

1. Un dibujo posible. Las próximas lecciones usan estos números:

```mermaid
flowchart LR
    visitor([Person without a login])
    supplier([Browser of a supplier])
    staff([Browser of the staff])
    accounting([Accounting system])
    carrier([System of the carrier])
    page([Page at the tracking address])
    portal[Portal]
    base[(stockgate.db)]
    files[(documents)]
    visitor -->|F1 name, password, reset code| portal
    supplier -->|F2 cookie, search, comment, price, file| portal
    staff -->|F3 the same, for every company| portal
    accounting -->|F4 key, to read every order| portal
    carrier -->|F5 number and status of an order| portal
    portal -->|F6 request to a typed address| page
    portal <-->|F7 all the tables| base
    portal <-->|F8 files of each order| files
```

El flujo de cada dirección:

| Flujo | Direcciones |
|---|---|
| F1 | `/login`, `/forgot`, `/reset`, `/health` |
| F2 y F3 | `/logout`, `/mail`, `/profile`, `/staff/people` y todo lo de `/orders` |
| F4 | `/feed/orders` |
| F5 | `/webhooks/deliveries` |
| F6 | Empieza cuando una persona envía el formulario a `/orders/{order_id}/tracking` |

2. El archivo `stockgate.db`, que casi todas las funciones leen por medio de `database`, y la carpeta `documents`, que `order_page` lista y `read_document` abre. Es fácil olvidar la segunda, porque no es una base de datos.
3. F6. La función `tracking` abre una dirección y muestra la respuesta, y quien rellena el formulario elige la dirección. Guarda este flujo para la próxima lección.

Tu dibujo está bien cuando tiene los dos sistemas, los dos almacenes y el flujo que sale, cuando cada flecha dice qué viaja y cuando un colega puede explicar el portal con solo mirarlo.

[Volver a la lección](../drawing-the-data-flow/README.es.md)

## Fronteras de confianza

1. Una tabla posible. F6 está en la lección:

| Flujo | Otro lado, y prueba | Entra | Sale |
|---|---|---|---|
| F1 | Cualquiera. Ninguna todavía: `login` crea la prueba aquí | Un nombre, una contraseña o un código, tantas veces como quiera | "Wrong name or password", o una sesión |
| F2 | Un proveedor. La cookie, en `current_person` | Direcciones, búsquedas, comentarios, precios y archivos, de cualquier forma | Páginas con datos de una empresa |
| F3 | Los empleados. La misma cookie, y la columna `role` | Lo mismo que en F2 | Datos de todas las empresas, con textos que escribieron los proveedores |
| F4 | El sistema de contabilidad. Una clave, en `feed` | Solo la clave | Todos los pedidos, con su precio |
| F5 | Alguien que dice ser el transportista. Ninguna | El número de cualquier pedido, y `sent` o `delivered` | "received", también para un pedido que no existe |
| F7 | Nuestro archivo. Quien pueda leer la carpeta | Textos que los visitantes escribieron antes | Todo, incluidas las contraseñas guardadas |
| F8 | Nuestra carpeta. Quien pueda leerla | Archivos que enviaron los proveedores, de cualquier tipo | Los mismos archivos, abiertos por otra persona |

2. La función `orders` la tiene: `company = :company` mantiene a cada proveedor en su propia lista. La función `find_order` debería tenerla. Recibe `person` y nunca la compara con el pedido, y otras seis funciones dependen de ella.
3. La respuesta es `200`: un desconocido recibe una página que describe las entradas del portal, incluidos el feed y el aviso del transportista. Por sí sola no abre nada, porque ocultar una dirección no protege. Pero fue una decisión que nadie tomó. Añádela a F1. En un portal que solo usan navegadores y dos socios, el equipo puede desactivar la página.

Una buena tabla dice "ninguna" donde no hay prueba, tiene algo en "sale" en todas las filas y no escribe "confiable" junto a la base de datos.

[Volver a la lección](../trust-boundaries/README.es.md)

## Encontrar amenazas con STRIDE

Una lista posible para las tres preguntas juntas. La tuya puede tener otras amenazas y otros números. Las próximas lecciones usan estos:

| Número | Flujo | Letra | Amenaza |
|---|---|---|---|
| T1 | F5 | S | Cualquiera se hace pasar por el transportista y marca un pedido como entregado |
| T2 | F1 | S | Un desconocido prueba miles de contraseñas hasta que una abre una cuenta |
| T3 | F2 | S | Un proveedor cambia el número de la sesión en la cookie y actúa como otra persona |
| T4 | F2 | I | Un proveedor abre el pedido de un competidor y lee su precio y sus documentos |
| T5 | F2 | E | Un proveedor envía un campo `role` con el perfil y se convierte en empleado |
| T6 | F2 | E | Un proveedor escribe un comentario con un script, y se ejecuta en el navegador de un empleado con los permisos de ese empleado |
| T7 | F2 | R | Un proveedor cambia un precio y lo niega. El portal no guarda el precio anterior, ni quién lo cambió, ni cuándo |
| T8 | F2 | T | Un proveedor cambia el precio de un pedido abierto de un competidor o reemplaza uno de sus documentos |
| T9 | F2 | D | Un proveedor envía documentos enormes hasta llenar el disco, y el portal deja de funcionar para todos |
| T10 | F6 | I | Un proveedor escribe una dirección interna, y el portal muestra una página que solo el servidor alcanza |
| T11 | F6 | D | Un proveedor pide muchas páginas lentas al mismo tiempo, y cada una deja una parte del portal esperando algunos segundos |
| T12 | F4 | I | Un exempleado que guardó la clave del feed lee todos los pedidos |

En F6, la S también es posible: la página puede hacerse pasar por el transportista, porque nada demuestra quién respondió. El ejemplo lo guarda como una nota.

Una buena lista tiene:

- frases en las que alguien hace algo con un activo, y no solo nombres de técnicas;
- al menos una amenaza de una persona que ya está adentro;
- al menos una R y una D, que son fáciles de saltarse;
- el flujo de cada amenaza, para que cualquiera encuentre el código.

[Volver a la lección](../finding-threats-with-stride/README.es.md)

## Ordenar por riesgo

1. Las otras nueve amenazas, en un orden posible:

| Amenaza | Impacto | Facilidad | Decisión |
|---|---|---|---|
| T3, sesión de otra persona | Alto: actúa como cualquiera que haya iniciado sesión, incluido un empleado | Alta: las sesiones son 1, 2, 3 | Reducir |
| T4, lee el pedido de un competidor | Alto: el precio deja de ser secreto, y eso no se deshace | Alta: una cuenta y un dígito en la dirección | Reducir |
| T8, cambia datos de un competidor | Alto: se pierde un pedido o se sigue un documento falso | Alta: la misma que T4 | Reducir, junto con T4 |
| T1, aviso falso | Alto: alguien paga por lo que no llegó | Alta: sin cuenta, una petición | Reducir |
| T2, muchas contraseñas | Alto: la cuenta completa | Media: depende de una contraseña débil, y nada frena los intentos | Reducir |
| T6, script en un comentario | Alto: actúa con los permisos de un empleado | Media: el atacante escribe un script, y un empleado tiene que abrir el pedido | Reducir |
| T12, clave de un exempleado | Alto: los precios de todas las empresas | Media: solo para quien ya vio el código | Reducir |
| T10, dirección interna | Alto hasta que alguien lo compruebe: nadie enumeró lo que alcanza el servidor | Media: una cuenta, y encontrar una dirección que responda | Evitar o reducir |
| T7, niega un cambio | Medio: una discusión que nadie puede resolver | Alta: ocurre sin ningún esfuerzo | Reducir |

2. Un orden: T5, T3, T4. T5 va antes de T3, porque da el rol de empleado en cualquier momento, y T3 necesita a alguien con la sesión abierta. T3 va antes de T4, porque quien actúa como otra persona también puede cambiar cosas en su nombre. Un orden distinto sirve si las frases convencen.
3. Reducir: el portal abre solo las direcciones de los transportistas que eligió Nortefrio. Evitar: la página del pedido muestra un enlace común, y lo abre el navegador de la persona, así que el servidor nunca sale. Aceptar: "no sabemos qué alcanza el servidor y convivimos con eso". La tercera es difícil de defender, porque nadie sabe qué está aceptando. La segunda necesita menos código y también termina con T11. La guía mantiene la función porque M07 enseña a reducir este riesgo.

Una buena sección tiene un motivo en cada celda, al menos una amenaza que no es "alta", una decisión para cada fila y, para cada una aceptada, un nombre y una fecha.

[Volver a la lección](../ordering-by-risk/README.es.md)

## Requisitos de seguridad

1. Una versión posible:

- **T1:** quien envía un aviso de entrega sin prueba de ser el transportista recibe 401, y el estado del pedido no cambia. El aviso del transportista real sigue funcionando.
- **T5:** un proveedor que envía el perfil con un campo `role` sigue siendo proveedor. El teléfono y el saludo siguen cambiando.
- **T7:** cuando alguien cambia un precio, el portal guarda quién, cuándo, el precio anterior y el nuevo, y los empleados pueden leerlo.
- **T9:** un proveedor que envía un documento de más de 5 MB recibe 413, y no se guarda nada. Los 5 MB son un número de este ejemplo: pregunta a quienes envían los documentos.

T9 necesita una frase más, porque muchos archivos pequeños también llenan un disco: un límite de documentos por pedido.

2. El requisito habla del efecto, así que la prueba acepta un portal que ignora el campo y también uno que rechaza el formulario:

```python
@pytest.mark.xfail(strict=True, reason="T5, waits for M04")
def test_a_supplier_does_not_change_its_role(log_in):
    ana = log_in("ana")
    ana.post("/profile", data={"phone": "555-0101", "greeting": "Hello", "role": "staff"})
    assert "ana, Serra Azul, supplier" in ana.get("/profile").text
```

Sin la marca, falla porque la página muestra `ana, Serra Azul, staff`. Con las dos marcas, la suite completa de `my-stockgate` termina así:

```text
39 passed, 2 xfailed in 1.40s
```

3. Los buenos nombres dicen la regla, para que una línea roja ya sea un informe:

```text
test_a_notice_without_proof_does_not_change_an_order
test_a_price_change_keeps_who_when_and_the_old_price
test_a_document_that_is_too_large_is_refused_and_not_saved
```

4. No tiene acción ni respuesta, así que divídelo en frases que puedan ser falsas. Por ejemplo: "después de 5 contraseñas incorrectas para el mismo nombre desde la misma dirección, el siguiente intento recibe 429, incluso con la contraseña correcta". Y, para una base de datos copiada: "no se puede descubrir rápidamente una contraseña común a partir de lo que guarda la base de datos". La segunda todavía necesita un número: ¿cuántos intentos por segundo acepta el equipo? Sin él, "rápidamente" vuelve a ser un deseo.

Tus requisitos están bien cuando cada uno tiene el número de una amenaza, una respuesta o un efecto que pueda ser falso, y el uso que debe seguir funcionando.

[Volver a la lección](../security-requirements/README.es.md)

## Mantener el modelo al día

1. Las tres respuestas son "sí". Entradas: el formulario que invita y la dirección que recibe el enlace. Almacén: las invitaciones que esperan. Personas: un colega que solo conoce el proveedor y un servicio de correo que lleva el enlace. El cambio más grande es otro: hasta hoy solo Nortefrio decidía quién tiene cuenta, y ahora también decide un proveedor.

| Número | Letra | Amenaza |
|---|---|---|
| T13 | E | Un proveedor cambia la empresa en la invitación y crea una cuenta dentro de un competidor |
| T14 | S | Alguien adivina el enlace, o usa uno que fue reenviado o que ya se usó |
| T15 | S | Un colega deja al proveedor, y la cuenta sigue funcionando. Nortefrio nunca supo que esa persona existía |
| T16 | D | Un proveedor envía miles de invitaciones a desconocidos en nombre de Nortefrio |

Requisitos: "la cuenta de una invitación pertenece a la empresa de quien invitó, sin importar lo que envíe el formulario" (T13) y "un enlace que ya se usó, o que tiene más de dos días, recibe 400 y no crea ninguna cuenta" (T14). T15 pide una página que cierre cuentas, que el portal todavía no tiene. Los dos días son una elección de este ejemplo.

2. Este es el resultado del modelo de ejemplo, T1 a T12, junto con los dos fallos que corregiste en M00:

| Resultado | Fallos |
|---|---|
| Sí, 11 | `notice-without-a-signature` (T1), `unlimited-password-guesses` (T2), `predictable-session` (T3), `order-of-another-company` (T4 y T8), `role-changed-by-the-profile` (T5), `script-in-a-comment` (T6), `attack-without-a-trace` (cerca de T7: no se registra nada), `address-inside-the-network` (T10), `key-in-the-code` (T12), y los dos de M00, `staff-page-open-to-suppliers` y `price-changed-after-the-approval` |
| En parte, 6 | `sql-in-the-search` y `file-outside-the-folder` (otros caminos hacia T4), `predictable-reset-code`, `session-survives-the-logout` y `cookie-readable-by-scripts` (otros caminos para actuar como otra persona), `page-sent-as-a-document` (otro camino hacia T6) |
| No, 5 | `greeting-runs-as-a-template`, `error-with-details`, `form-sent-by-another-site`, `page-inside-another-page`, `fast-password-hash` |

Espera varios "en parte". El modelo dice que un competidor querrá los precios, y no dice que la búsqueda es uno de los caminos. Para eso necesitas saber cómo funciona cada técnica, y es lo que enseñan los próximos módulos.

3. Las preguntas que faltaron en el ejemplo:

- **Otro sitio** (dos fallos): nadie lo dibujó. El navegador de Ana también abre otras páginas, y una de ellas puede enviar un formulario al portal o mostrar el portal dentro de ella. La pregunta es "¿quién más habla a través de este navegador?".
- **La página de error:** la pregunta I de STRIDE se hizo sobre los pedidos, y no sobre lo que sale cuando algo falla.
- **El hash de las contraseñas:** F7 está en la tabla de las fronteras, pero nadie hizo las seis preguntas ahí. "¿Y si alguien copia este archivo?" lo encuentra.
- **El saludo:** parecía un texto. La pregunta es "¿qué programa lee este texto, y qué puede pedirle el texto?".

El ejemplo también tiene cosas que no están en la lista: documentos que llenan el disco (T9), páginas lentas (T11), una cuenta que nadie puede cerrar y la página `/docs` abierta a desconocidos. La lista tiene los fallos que nosotros plantamos, y no todos los riesgos del portal.

Tu comparación está bien cuando cada "no" se convirtió en una pregunta que puedes hacer la próxima vez. La cantidad de "sí" importa poco.

[Volver a la lección](../keeping-the-model-alive/README.es.md)

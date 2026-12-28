# Receptor de webhook firmado

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Recibir avisos firmados, rechazar los antiguos y los repetidos y cambiar la clave sin perder ninguno.

**Nivel:** Mid-level · **Tiempo:** 6-8 horas · **Antes:** [Webhooks firmados](../../modules/m07/signed-webhooks/README.es.md), [Cambiar una clave en uso](../../modules/m06/changing-a-key-in-use/README.es.md)

## Contexto

Un teatro vende entradas, y una empresa de pagos le avisa sobre cada pago. Algunas personas pagan en partes, así que un pago puede tener varios avisos. Los avisos están firmados, y el receptor del teatro debería comprobar la firma.

No la comprueba. En la primera semana se rechazaron avisos buenos, nadie sabía por qué, y alguien hizo opcional la firma "hasta que entendamos". También se contó dinero dos veces, algunos pagos volvieron de `refunded` a `paid`, y un aviso llegó antes de que la taquilla guardara el pago, y se perdió. Ahora la empresa de pagos te pide cambiar la clave.

Este es el contrato con la empresa. Ella lee tu estado como una instrucción:

| Tu respuesta | Lo que hace la empresa |
|---|---|
| 200 | El aviso fue entregado. No se envía otra vez |
| 4xx | No se envía otra vez. Va a una lista que lee una persona |
| 5xx, o ninguna respuesta | Se envía otra vez durante tres días, con el mismo `id`, una hora nueva y una firma nueva |

## Requisitos

1. `POST /notices` tiene los encabezados `Notice-Time`, en segundos desde 1970, y `Notice-Signature`, el HMAC-SHA256 en hexadecimal de la hora, un punto y los bytes exactos del cuerpo. Sin una firma buena, 401.
2. La hora puede diferir de la nuestra en 300 segundos, hacia los dos lados. Más que eso, o una hora que no es un número entero, es 401.
3. El cuerpo tiene `id`, `payment`, `sequence`, `status` (`partial`, `paid` o `refunded`) y `amount` en centavos, negativo cuando el dinero vuelve. Un cuerpo firmado que no tiene esta forma es 422. Un campo desconocido se ignora.
4. Cada `id` cuenta una vez, también tres días después. Uno repetido recibe 200 y no cambia nada.
5. Los avisos pueden llegar en cualquier orden. `received` es la suma de todos los montos, y `status` es el de la mayor `sequence`.
6. Un pago que todavía no conocemos recibe 503 con `Retry-After`. Cuando el mismo aviso vuelve y el pago existe, cuenta.
7. Un fallo nuestro, como una base de datos ocupada, es 5xx y no deja nada a medias.
8. `create_app` recibe una o dos claves, cada una con 32 caracteres o más, y acepta avisos de cualquiera de ellas. Con otras claves, lanza `ValueError`.
9. El log dice qué clave firmó un aviso, por su posición, y nunca la clave.
10. `key-change.md` tiene los pasos del cambio, para que ningún aviso reciba 401 por su causa. Escribe en cualquier idioma.

## Inicio

Ejecuta los dos comandos en la carpeta de la guía, con el entorno de tu Stockgate activo. El primero crea el proyecto al lado de la guía. El segundo lo comprueba tantas veces como quieras, y nunca lo cambia:

```bash
python practice/exercise.py start m09/signed-webhook-receiver ../signed-webhook-receiver
python practice/exercise.py check m09/signed-webhook-receiver ../signed-webhook-receiver
```

El servicio recibe las claves de la variable `WEBHOOK_KEYS`, con una coma entre dos de ellas. Crea una solo para la práctica e inicia el servicio en la carpeta nueva. En Bash:

```bash
export WEBHOOK_KEYS=$(python -c "import secrets; print(secrets.token_hex(32))")
echo $WEBHOOK_KEYS
python -m app
```

En PowerShell:

```powershell
$env:WEBHOOK_KEYS = python -c "import secrets; print(secrets.token_hex(32))"
echo $env:WEBHOOK_KEYS
python -m app
```

El programa `send.py` hace el papel de la empresa. En otra terminal, empieza un pago y envía un aviso, con tu clave en el lugar de `KEY`:

```bash
python -c "import httpx2; print(httpx2.put('http://127.0.0.1:8010/payments/P-1').status_code)"
python send.py KEY P-1 1 partial 1500
```

`--id` repite un identificador y `--age` hace viejo un aviso. El pago está en `http://127.0.0.1:8010/payments/P-1`. Tu primera pregunta es por qué este aviso bueno recibe 401. La respuesta es también el motivo de la firma opcional.

## Qué ve el verificador

El verificador hace el papel de una empresa con otro programa: otros espacios, otro orden de los campos y un campo que no conoces. Mueve el reloj, cambia la clave en tres pasos, bloquea la base de datos por un momento y lee `status` y `received`.

No puede ver si comparas las firmas en tiempo constante, qué dice tu log, ni si tu documento es bueno: solo busca un `TODO` olvidado. La [solución](solution/README.es.md) tiene un ejemplo del documento.

## Rúbrica

| Criterio | Falta trabajo | Bien | Muy bien |
|---|---|---|---|
| Prueba de origen | Algún camino entra sin firma | Bytes exactos, con la hora, tiempo constante | Nada lee el cuerpo antes de la comprobación |
| Una vez, en cualquier orden | Una repetición o un aviso tardío cambia el resultado | El estado final es el mismo en todo orden | Sabes decir por qué `id` y `sequence` son necesarios |
| Respuestas | Todos los problemas tienen el mismo estado | Cada estado causa la acción correcta de la empresa | Pensaste en quién lee la lista de los 4xx |
| Cambio de la clave | Hay un paso en que se rechaza un aviso bueno | El receptor aprende primero y olvida al final | Dice cómo saber que cada paso terminó, cómo volver y qué cambia si la clave se filtró |

## Extensiones

1. La tabla `notices` solo crece. ¿Cuándo puedes borrar una línea?
2. Un pago tiene un error de escritura y nunca existirá aquí. ¿Qué pasa con su aviso, y qué mejorarías?

---

[Guía](../../docs/localized/README.es.md) · [Solución](solution/README.es.md) · [Anterior: Envío de documentos](../document-upload/README.es.md) · [Siguiente: Revisión de un servicio heredado](../inherited-service-review/README.es.md)

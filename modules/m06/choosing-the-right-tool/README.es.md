# Hash, firma o cifrado

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Elegir entre hash, firma y cifrado según la pregunta que hay que responder

## Prerrequisitos

[Encabezados con motivo](../../m05/headers-with-a-reason/README.es.md) y tu carpeta `my-stockgate`, con las correcciones de M05.

## Conceptos

"Ciframos las contraseñas con SHA-256." "La clave está segura, está en base64." Las dos frases aparecen en proyectos reales, y las dos nombran la herramienta equivocada. Empieza por la pregunta que necesitas responder, y la herramienta sale de ella:

| Pregunta | Herramienta | Quién puede hacerlo | ¿Se puede deshacer? |
|---|---|---|---|
| ¿Cambió por accidente? | Hash, como SHA-256 | Cualquiera | No |
| ¿Viene de alguien que tiene nuestra clave? | HMAC | Quien tiene la clave | No |
| ¿Quién lo hizo, para personas que no deben poder hacerlo? | Firma | El dueño de la clave privada. Todos pueden comprobar | No |
| ¿Quién puede leerlo? | Cifrado | Quien tiene la clave | Sí, con la clave |
| ¿Es esta la contraseña correcta? | Hash lento con sal | Cualquiera, despacio | No |

Base64 no está en la tabla. Solo escribe bytes con letras comunes, y cualquiera los lee de vuelta. No protege nada.

Ya usas dos de estas herramientas. El portal guarda el SHA-256 de cada identificador de sesión, el campo oculto de los formularios es un HMAC, y los códigos del teléfono son un HMAC de la hora.

Nunca inventes tu propio algoritmo, y no unas a mano las piezas de uno conocido. Un error ahí no produce ningún mensaje: todo parece funcionar. Python trae hashes y HMAC, y no trae cifrado. Para eso, usa una biblioteca mantenida, como [Fernet, de cryptography](https://cryptography.io/fernet.html), que oculta el texto y también nota un cambio.

## Ejemplos

Nortefrio envía una lista de precios, y alguien la cambia en el camino. Lee `practice/m06/choosing-the-right-tool/three_tools.py`. Estas son sus dos funciones importantes:

```python
def fingerprint(message):
    """A hash. Anyone can calculate it."""
    return hashlib.sha256(message).hexdigest()


def seal(message, key):
    """An HMAC. Only who has the key can calculate it."""
    return hmac.digest(key, message, "sha256").hex()
```

Ejecútalo desde `my-stockgate`:

```bash
python ../application-security-study-guide/practice/m06/choosing-the-right-tool/three_tools.py
```

## Resultados esperados

```text
base64, on the way:            UGFwZXIgYm94ZXM6IDEyMDAw
base64, read by anyone:        Paper boxes: 12000
hash, list changed:            refused
hash, list and hash changed:   accepted
HMAC, nothing changed:         accepted
HMAC, list and seal changed:   refused
```

Mira la cuarta línea. Un hash enviado junto con el mensaje no detiene a un atacante, que cambia el mensaje y vuelve a calcular el hash. En la última línea, el atacante tiene que adivinar la clave, y el sello se rechaza. Los comandos de este módulo se ejecutaron en Linux.

## Errores comunes

Cifrar contraseñas: quien obtiene la clave las lee todas, y el portal nunca necesita leer una. Ocultar un teléfono detrás de un hash: los teléfonos posibles son pocos, y un programa los prueba todos. Unir la clave y el mensaje en un SHA-256 común: usa HMAC, que se hizo para esto. Creer que el cifrado demuestra quién envió un texto: algunas formas no notan un cambio.

## Seguridad

La clave del ejemplo se crea en cada ejecución y desaparece. Nunca pegues una clave ni una contraseña reales en un sitio que "decodifica" o "calcula" por ti: desde ese momento, otra persona la tiene.

## Actividad guiada

1. Elige la herramienta para cada caso y escribe la pregunta que responde: (a) comprobar que una copia de seguridad se copió sin daños; (b) el transportista debe demostrar que un aviso de entrega es suyo; (c) guardar la cuenta bancaria de un proveedor, que los empleados tienen que leer; (d) publicar un programa que miles de personas van a comprobar; (e) guardar un código de recuperación con 256 bits aleatorios; (f) guardar una contraseña.
2. En `people`, la columna `second_factor` tiene el secreto del teléfono como texto plano. ¿Por qué el portal no puede guardar solo su hash? Un colega propone cifrarlo con una clave escrita en la misma base de datos. Di qué cambia para quien copia el archivo y propón un lugar mejor para la clave.
3. Con tu lugar mejor, nombra dos ataques que todavía leen el secreto.

Compara con la [respuesta](../answers/README.es.md#hash-firma-o-cifrado).

## Resumen

Pregunta primero: ¿cambió, quién lo hizo, quién puede leerlo, o es la contraseña correcta? Hash, HMAC o firma, cifrado y hash lento responden en este orden. Base64 no responde ninguna. Usa una herramienta conocida y decide dónde vive su clave.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Siguiente: Actualizar contraseñas guardadas](../upgrading-stored-passwords/README.es.md)

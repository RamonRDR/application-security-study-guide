# Comprobar el otro lado

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Mantener activa la comprobación de certificados en un cliente y explicar qué se pierde sin ella

## Prerrequisitos

[Números que nadie adivina](../numbers-nobody-can-guess/README.es.md) y el programa `openssl`. La mayoría de los sistemas Linux lo tiene. En Windows, el script encuentra el que viene con Git. Si no tienes ninguno, lee los resultados de abajo.

## Conceptos

Un programa envía la clave del feed a un socio por HTTPS. Un día se detiene con `CERTIFICATE_VERIFY_FAILED`. Alguien busca el mensaje, encuentra `verify=False`, y el programa vuelve a funcionar. También funcionaría si estuviera hablando con otra persona.

HTTPS oculta la conversación a la red. ¿Pero la oculta entre tú y quién? El certificado responde, y el cliente hace dos comprobaciones antes de enviar nada:

- **¿Quién lo firmó?** Una autoridad en la que este equipo confía, directamente o por medio de otras. Las fechas también se comprueban aquí.
- **¿De quién es?** El nombre en el certificado es el nombre al que llamaste. Cualquiera puede tener un certificado válido para un dominio propio.

En Python, `ssl.create_default_context()` hace las dos, y `urllib.request` también, sin ninguna opción. Apagarlas mantiene el cifrado y pierde la respuesta a "quién". Un atacante en el medio, como el dueño de una red wifi falsa, recibe tu clave bien cifrada.

A veces el error es legítimo: una empresa tiene su propia autoridad para los servidores internos, y tu equipo no la conoce. La corrección es agregar esa autoridad, y no dejar de comprobar. Para lo demás que protege TLS, mira [HTTPS y certificados](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m05/https-tls/README.es.md), opcional.

## Ejemplos

Copia la carpeta de la lección, desde la carpeta que contiene `application-security-study-guide`:

```bash
cp -r application-security-study-guide/practice/m06/checking-the-other-side my-tls
cd my-tls
```

El archivo `clients.py` tiene cuatro formas de preparar un cliente. Estas son tres de ellas:

```python
def no_checks(authority):
    """What `verify=False` does in other libraries."""
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    return context


def no_name(authority):
    """It checks who signed the certificate, and not whose certificate it is."""
    context = ssl.create_default_context(cafile=authority)
    context.check_hostname = False
    return context


def one_more_authority(authority):
    """Every check stays on, and the authority of the practice is accepted too."""
    context = ssl.create_default_context()
    context.load_verify_locations(authority)
    return context
```

La cuarta, `default`, no cambia nada. El programa `try_clients.py` crea certificados en una carpeta temporal e inicia tres servidores en `127.0.0.1`, uno a la vez. El `partner` es el correcto. El `impostor` dice que es la misma dirección, con un certificado de una autoridad que inventó. El `neighbor` tiene un certificado verdadero de nuestra autoridad, para otro nombre. Cada cliente intenta enviar una clave de práctica a cada servidor. Anota los doce resultados que esperas y ejecútalo:

```bash
python try_clients.py
```

## Resultados esperados

```text
partner   default             refused: unable to get local issuer certificate
partner   no_checks           has the key
partner   no_name             has the key
partner   one_more_authority  has the key
impostor  default             refused: unable to get local issuer certificate
impostor  no_checks           has the key
impostor  no_name             refused: unable to get local issuer certificate
impostor  one_more_authority  refused: unable to get local issuer certificate
neighbor  default             refused: unable to get local issuer certificate
neighbor  no_checks           has the key
neighbor  no_name             has the key
neighbor  one_more_authority  refused: IP address mismatch, certificate is not valid for '127.0.0.1'.
```

Solo el último cliente entrega la clave al socio y a nadie más. `no_checks` la entrega a todos. `no_name` parece cuidadoso, y cae ante cualquiera que tenga un certificado de la misma autoridad. El primer cliente también es seguro: rechazó al socio, y un error es mejor que una clave en la mano equivocada.

## Errores comunes

"Es solo para las pruebas": la línea llega a producción con el resto, así que usa ahí una autoridad de pruebas. "Es solo la red interna": el atacante de M01 puede ser un colega o un equipo infectado. Ocultar el aviso que la biblioteca muestra sobre esto: el agujero es el mismo, y más silencioso. Un error después de meses de trabajo normal: el certificado probablemente venció, y el dueño del servidor tiene que renovarlo. "This program needs openssl": mira los prerrequisitos.

## Seguridad

Las claves privadas de la práctica viven un segundo y se borran con su carpeta. Nunca hagas commit de una clave privada, ni de una de pruebas. Y nunca agregues una autoridad a todo tu sistema por un ejercicio: desde ese momento, quien tiene su clave puede imitar cualquier sitio para ti. Aquí, solo un contexto confía en ella.

## Actividad guiada

1. `one_more_authority` confía en las autoridades del equipo y también en la nuestra. Escribe `only_ours`, un cliente que confía solo en la nuestra, y agrégalo a `CLIENTS`. Predice sus tres resultados. ¿Cuándo es una elección mejor?
2. Cuatro solicitudes llegan a tu equipo. Di qué haces con cada una: (a) "expired certificate" en un socio, y el informe debe salir hoy; (b) un servidor interno con la autoridad de la empresa; (c) "certificate is not valid for" cuando llamas al servidor por su número, como `10.0.0.5`; (d) un programa que apagó las comprobaciones hace dos años y "nunca tuvo un problema".
3. Escribe las palabras que buscarías en el código de tu equipo para encontrar comprobaciones apagadas.

Compara con la [respuesta](../answers/README.es.md#comprobar-el-otro-lado).

## Resumen

El cifrado sin comprobar el otro lado protege la conversación con cualquiera, incluido el atacante. Mantén la comprobación de la autoridad y del nombre. Cuando se rechaza un servidor bueno, corrige el certificado o agrega su autoridad a ese cliente.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Números que nadie adivina](../numbers-nobody-can-guess/README.es.md) · [Siguiente: Cambiar una clave en uso](../changing-a-key-in-use/README.es.md)

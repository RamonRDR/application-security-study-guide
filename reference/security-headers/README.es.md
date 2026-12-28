# Encabezados de seguridad

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Lo que cada encabezado le pide al navegador, el valor que envía Stockgate y lo que cuesta.

## Content-Security-Policy

Le dice al navegador qué puede cargar y ejecutar una página. Un script que entra cuando falla el escape no se ejecuta.

**Forma**

```http
Content-Security-Policy: directive source source; directive source
```

**Ejemplo**

```http
Content-Security-Policy: default-src 'none'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'
```

**Cuidado:** `'unsafe-inline'` para scripts devuelve casi todo lo que la política le quitó al atacante. Para un script dentro de la página, usa un nonce nuevo en cada respuesta.

**Aprende:** [Política de contenido (CSP)](../../modules/m05/content-security-policy/README.es.md) · [Documentación](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy)

## frame-ancestors

La directiva de la política que dice quién puede mostrar esta página dentro de otra. Detiene el clickjacking.

**Forma**

```http
Content-Security-Policy: frame-ancestors 'none'
Content-Security-Policy: frame-ancestors 'self'
Content-Security-Policy: frame-ancestors https://partner.example
```

**Ejemplo**

```python
assert "frame-ancestors 'none'" in HEADERS["Content-Security-Policy"]
```

**Cuidado:** `default-src 'none'` no la cubre, así que escríbela. Funciona solo en el encabezado, y no en una etiqueta `meta` de la página.

**Aprende:** [Páginas dentro de páginas](../../modules/m05/pages-inside-pages/README.es.md) · [Documentación](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/frame-ancestors)

## X-Frame-Options

La forma más antigua de negarse a ser mostrado dentro de otra página. Mantenlo para navegadores antiguos, con el mismo sentido que la política.

**Forma**

```http
X-Frame-Options: DENY
X-Frame-Options: SAMEORIGIN
```

**Ejemplo**

```http
X-Frame-Options: DENY
```

**Cuidado:** `ALLOW-FROM` es obsoleto, y los navegadores modernos ignoran el encabezado entero cuando lo encuentran. Para aceptar a un socio, usa `frame-ancestors`.

**Aprende:** [Páginas dentro de páginas](../../modules/m05/pages-inside-pages/README.es.md) · [Documentación](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Frame-Options)

## X-Content-Type-Options

Le dice al navegador que crea en el tipo declarado y no adivine otro por el contenido. Un documento que parece una página no se abre como página.

**Forma**

```http
X-Content-Type-Options: nosniff
```

**Ejemplo**

```http
Content-Type: application/pdf
X-Content-Type-Options: nosniff
```

**Cuidado:** El tipo declarado debe ser correcto. Si el tipo viene del visitante y dice `text/html`, el navegador obedece. Los scripts y estilos con un tipo equivocado dejan de funcionar.

**Aprende:** [Encabezados con motivo](../../modules/m05/headers-with-a-reason/README.es.md) · [Documentación](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Content-Type-Options)

## Referrer-Policy

Decide cuánto de la dirección de tu página va al siguiente sitio. Otro sitio no se entera de qué pedido estaba abierto.

**Forma**

```http
Referrer-Policy: same-origin
Referrer-Policy: strict-origin-when-cross-origin
```

**Ejemplo**

```http
Referrer-Policy: same-origin
```

**Cuidado:** `no-referrer` parece más estricto, y entonces el navegador envía `Origin: null` en tus propios formularios. Un portal que comprueba el origen rechaza su propio inicio de sesión.

**Aprende:** [Encabezados con motivo](../../modules/m05/headers-with-a-reason/README.es.md) · [Documentación](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Referrer-Policy)

## Cross-Origin-Resource-Policy

Impide que otro origen cargue tu respuesta como imagen, script u otro recurso de su página.

**Forma**

```http
Cross-Origin-Resource-Policy: same-origin
Cross-Origin-Resource-Policy: same-site
Cross-Origin-Resource-Policy: cross-origin
```

**Ejemplo**

```http
Cross-Origin-Resource-Policy: same-origin
```

**Cuidado:** No es CORS: cierra la carga de un recurso, y no abre una lectura. Las imágenes que otros sitios deben mostrar piden otro valor.

**Aprende:** [Encabezados con motivo](../../modules/m05/headers-with-a-reason/README.es.md) · [Documentación](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cross-Origin-Resource-Policy)

## Cross-Origin-Opener-Policy

Separa tu ventana de una página de otro origen que la abrió, para que esa página no mantenga ningún control sobre ella.

**Forma**

```http
Cross-Origin-Opener-Policy: same-origin
Cross-Origin-Opener-Policy: same-origin-allow-popups
```

**Ejemplo**

```http
Cross-Origin-Opener-Policy: same-origin
```

**Cuidado:** Un inicio de sesión o un pago que abre una ventana de otro sitio puede dejar de funcionar. Prueba ese camino antes de enviar el encabezado a todos.

**Aprende:** [Encabezados con motivo](../../modules/m05/headers-with-a-reason/README.es.md) · [Documentación](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cross-Origin-Opener-Policy)

## Cache-Control: no-store

Pide a toda caché que no guarde la respuesta. En un equipo compartido, el botón "atrás" no muestra un pedido después del logout.

**Forma**

```http
Cache-Control: no-store
```

**Ejemplo**

```python
return pages.TemplateResponse(request, "second_factor.html", {"person": person, "secret": secret},
                              headers={"Cache-Control": "no-store"})
```

**Cuidado:** `no-cache` es otra cosa: deja que la caché guarde la respuesta y pregunte antes de usarla. Una imagen pública no necesita `no-store`, y se vuelve más lenta con él.

**Aprende:** [Encabezados con motivo](../../modules/m05/headers-with-a-reason/README.es.md) · [Documentación](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cache-Control)

## Strict-Transport-Security

Le pide al navegador que use solo HTTPS con este host durante un número de segundos. También se conoce como HSTS.

**Forma**

```http
Strict-Transport-Security: max-age=seconds
```

**Ejemplo**

```python
if os.environ.get("STOCKGATE_HTTPS") == "1":
    sent = {**HEADERS, "Strict-Transport-Security": "max-age=31536000"}
```

**Cuidado:** El navegador lo recuerda, y solo una respuesta por un HTTPS que funciona puede deshacerlo. Empieza con un tiempo corto, y agrega `includeSubDomains` solo con la lista de todos los subdominios.

**Aprende:** [Encabezados con motivo](../../modules/m05/headers-with-a-reason/README.es.md) · [Documentación](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Strict-Transport-Security)

---

[Guía](../../docs/localized/README.es.md) · [Referencia](../README.es.md) · [Anterior: Ataques por el navegador](../browser-attacks/README.es.md) · [Siguiente: Elecciones de criptografía](../cryptography-choices/README.es.md)

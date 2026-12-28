# Scripts en un comentario

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Demostrar un XSS almacenado y escapar cada valor para el lugar donde aparece

## Prerrequisitos

[En qué confía el navegador](../what-the-browser-trusts/README.es.md).

## Conceptos

El navegador protege el portal de los otros orígenes. No puede protegerlo de sus propias páginas. Si Bruno consigue poner un script dentro de la página de un pedido, el navegador ve un script de Stockgate. Se ejecuta con la sesión de quien está leyendo y puede hacer todo lo que esa persona puede. Cuando quien lee es Carla, puede aprobar un precio.

Esto es XSS, cross-site scripting. Aquí es **almacenado**: el texto espera en la base de datos, y todos los lectores lo reciben. Es otra vez la causa de M02. El texto de un visitante entra en el lenguaje de un intérprete, y ahora el intérprete es el navegador.

La defensa es **escapar**: escribir los caracteres de una forma que el navegador muestra y no obedece. Para un texto entre etiquetas, `&lt;` aparece en la pantalla como un signo de menor y nunca empieza una etiqueta. Pero una página tiene varios lenguajes, y cada lugar necesita su propia forma:

| Lugar | Lo que lo protege |
|---|---|
| Texto entre etiquetas | Escape de HTML, que Jinja2 hace por sí solo en el portal |
| Valor de un atributo | Escape de HTML **y** comillas alrededor del valor. Sin comillas, un espacio lo termina |
| Dirección en `href` | Acepta solo `http` y `https`, y después escapa. Una dirección que empieza con `javascript:` es un programa sin ningún carácter especial |
| Valor dentro de un script | Un texto JSON, con el signo de menor escrito como código. El escape de HTML no sirve aquí |

Escapa cuando se escribe la página, y no cuando se guarda el comentario. La base de datos guarda lo que la persona escribió, y solo la página conoce el lugar.

## Ejemplos

Inicia sesión como `ana`, abre el pedido 1 y envía este comentario. Es inofensivo: la imagen no existe, así que el navegador ejecuta `onerror`, que solo cambia el título de la pestaña por una suma.

```html
<img src="x" onerror="document.title = 111 * 111">
```

Ahora la demostración como prueba, en `tests/test_security.py`. No necesita un script. Si entra una etiqueta, también entra un script:

```python
def test_a_comment_is_only_text(log_in):
    page = log_in("ana").post("/orders/1/comments", data={"text": "<b>bold</b> & more"}).text
    assert "<b>bold</b>" not in page
    assert "&lt;b&gt;bold&lt;/b&gt; &amp; more" in page
```

La causa es una palabra en `app/templates/order.html`. Jinja2 escapa todos los valores de esta página, y `safe` le dice que no lo haga. Borra la línea de la marca y cambia la lista:

```html
<ul>{% for comment in comments %}<li>{{ comment.author }}: {{ comment.text }}</li>{% endfor %}</ul>
```

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py script-in-a-comment
```

## Resultados esperados

Antes de la corrección, el título de la pestaña pasa a ser `12321`, y la prueba muestra la etiqueta dentro de la página, abreviado aquí:

```text
E       assert '<b>bold</b>' not in '<!doctype h...dy>\n</html>'
```

Después de ella, inicia el portal otra vez. El comentario antiguo sigue en la base de datos, y ahora es solo un texto extraño en la pantalla. No hizo falta limpiar los datos. Vimos los dos casos en Chromium 159, en Linux. Las pruebas pasan, y el verificador muestra:

```text
1 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

## Errores comunes

Quitar la palabra `script` de los comentarios: la imagen de arriba no la contiene, y un texto honesto pierde una palabra. Rechazar todo signo de menor: `boxes < 5 kg` es un buen comentario, y los comentarios antiguos se siguen ejecutando. Escapar al guardar: la página escapa otra vez y muestra `&lt;` al lector. Usar `safe` para arreglarlo: el fallo ha vuelto. Creer que `HttpOnly` basta: el script no necesita leer la cookie, porque ya actúa dentro de la página.

## Seguridad

Una suma en un título demuestra el fallo por completo. Una demostración nunca necesita leer una cookie ni llamar a otra dirección. En un sistema que no es tuyo, incluso un texto almacenado inofensivo aparece ante personas reales, así que también necesita permiso y un plan para quitarlo.

## Actividad guiada

1. Copia el ejercicio, en la carpeta que contiene `application-security-study-guide`:

```bash
cp -r application-security-study-guide/practice/m05/scripts-in-a-comment labels
cd labels
python try_label.py
```

La función `label`, en `label.py`, escribe cuatro textos de un proveedor en cuatro lugares. Antes de ejecutarla, di qué necesita cada lugar. Después repara `label` hasta que las nueve líneas terminen en `ok`. El lector todavía debe ver cada texto como se escribió. No abras `fixed.py` antes de terminar.

2. Nortefrio quiere negrita en los comentarios, y un colega propone volver a poner `safe`. Propón otras dos formas.
3. Escribe una prueba que falle si alguien vuelve a usar `safe` en una plantilla del portal.

Compara con la [respuesta](../answers/README.es.md#scripts-en-un-comentario).

## Resumen

El texto de un visitante se convierte en script cuando la página lo escribe como parte de su propio lenguaje. Escápalo en el momento de escribir, en la forma del lugar: texto, atributo, dirección o script. Deja que la plantilla lo haga, y trata cada `safe` como una pregunta.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: En qué confía el navegador](../what-the-browser-trusts/README.es.md) · [Siguiente: Política de contenido (CSP)](../content-security-policy/README.es.md)

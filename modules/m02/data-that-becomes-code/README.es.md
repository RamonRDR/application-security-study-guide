# Datos que se convierten en código

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Reconocer la forma que comparten todas las inyecciones

## Prerrequisitos

[Mantener el modelo al día](../../m01/keeping-the-model-alive/README.es.md) y tu carpeta `my-stockgate`, con el entorno activo.

## Conceptos

Muchas veces un programa escribe un texto para que otro programa lo lea: una consulta para SQLite, una página para el navegador, una línea para el shell. El que lee es un **intérprete**: busca comandos dentro del texto y los obedece. Una **inyección** ocurre cuando una parte que debería ser solo un dato se obedece como un comando.

Todas las inyecciones tienen la misma forma:

1. Un texto se arma con dos orígenes: tu código y otra persona.
2. El texto va a un intérprete.
3. Nada en el texto dice dónde empieza y dónde termina la parte de la otra persona.

El tercer punto es la causa. El intérprete no sabe quién escribió cada letra. La corrección también es siempre la misma idea: enviar el dato separado del comando, o en un formato que marca sus límites. A veces lo más simple es no usar un intérprete.

## Ejemplos

El script `practice/m02/data-that-becomes-code/three_texts.py` comete el mismo error con tres intérpretes. Cada función `joined` arma un solo texto:

```python
eval(f"{weight} * 5")
db.execute(f"SELECT item FROM orders WHERE company = '{company}'")
f"status=open\nnote={note}\n"
```

Y cada función `apart` mantiene el dato separado:

```python
int(weight) * 5
db.execute("SELECT item FROM orders WHERE company = ?", (company,))
json.dumps({"status": "open", "note": note})
```

Predice qué hace cada una con el peso `1 + 1`, con la empresa `O'Brien Papers` y con una nota que tiene un salto de línea seguido de `status=approved`. Después ejecútalo en la carpeta `my-stockgate`:

```bash
python ../application-security-study-guide/practice/m02/data-that-becomes-code/three_texts.py
```

## Resultados esperados

```text
1. Python: weight 1 + 1
   joined: 6
   apart:  ValueError: invalid literal for int() with base 10: '1 + 1'
2. SQL: company O'Brien Papers
   joined: OperationalError: near "Brien": syntax error
   apart:  [('Envelopes',)]
3. Lines: a note with a line break
   joined: {'status': 'approved', 'note': 'Ready'}
   apart:  {'status': 'open', 'note': 'Ready\nstatus=approved'}
```

- **Python:** `eval` hizo una cuenta que escribió el visitante. El resultado, 6, demuestra que el texto se ejecutó, y `eval` también ejecutaría cualquier otra expresión.
- **SQL:** nadie atacó. Un nombre real tiene un apóstrofo, y el apóstrofo terminó el valor antes de tiempo. Muchas veces una inyección aparece primero como un defecto extraño.
- **Líneas:** el que lee es solo un bucle que separa líneas, y eso también es un intérprete. Un salto de línea bastó para cambiar el estado.

## Errores comunes

Buscar caracteres peligrosos: el apóstrofo es un peligro en SQL, nada en una página y parte de un nombre en la vida. Creer que solo SQL tiene inyecciones: cualquier formato con reglas puede tenerlas. Ver una f-string y llamarla inyección: pregunta antes quién escribió cada parte.

## Seguridad

Una cuenta y un apóstrofo bastan para demostrar una inyección. Si `1 + 1` se ejecuta, no necesitas borrar un archivo para saber qué más se ejecutaría.

## Actividad guiada

1. Para cada línea de `my-stockgate`, di quién escribió cada parte del texto, qué intérprete la lee y si hay una inyección: la consulta en `orders` y el saludo en `profile` (`app/orders.py` y `app/people.py`), y `{{ comment.text|safe }}` en `app/templates/order.html`.
2. La misma consulta tiene `{rule}`. ¿Eso es una inyección?
3. Un programa escribe `ana;Paper boxes;12000` en un archivo CSV con `";".join(...)`. ¿Qué nombre de artículo lo rompe, y qué usarías?

Compara con la [respuesta](../answers/README.es.md#datos-que-se-convierten-en-código).

## Resumen

Dos orígenes, un texto, un intérprete: esa es la forma de toda inyección. Pregunta quién escribió cada parte y quién lee el conjunto. Después envía el dato separado, o no uses un intérprete.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Siguiente: Validar en la frontera](../validating-at-the-border/README.es.md)

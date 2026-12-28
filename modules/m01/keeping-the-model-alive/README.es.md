# Mantener el modelo al día

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Actualizar el modelo de amenazas cuando un cambio añade una entrada, un almacén o un socio

## Prerrequisitos

[Requisitos de seguridad](../security-requirements/README.es.md), con las siete secciones de `threat-model.md` listas.

## Conceptos

Un modelo de amenazas empieza a envejecer el día en que se termina. La solución habitual, "revisar todo una vez al año", falla dos veces: los cambios del año llegan sin preguntas, y la revisión es tan larga que nadie la hace. Cuesta menos hacer tres preguntas en cada cambio, antes del código:

1. **¿Una entrada nueva?** Una dirección, un campo, un archivo o un mensaje que antes no existía.
2. **¿Un almacén nuevo?** Datos que empiezan a guardarse, o que ahora se guardan en un lugar más.
3. **¿Una persona o un socio nuevo?** Alguien que ahora puede hacer algo que antes no podía.

Tres veces "no" termina la conversación en un minuto. Un "sí" significa: dibuja el flujo nuevo, haz las seis preguntas solo ahí, ordena las amenazas nuevas y escribe los requisitos. El modelo cambia en el mismo pull request que el código, para que quien revisa uno revise el otro.

Otros eventos también abren el modelo: un incidente, un fallo que alguien encontró, un socio que se va y la fecha de un riesgo aceptado.

## Ejemplos

Nortefrio propone: "los proveedores verán sus pedidos en una aplicación móvil". Parece solo una pantalla nueva. Haz las tres preguntas antes de seguir.

## Resultados esperados

| Pregunta | Respuesta | Qué entra en el modelo |
|---|---|---|
| Entrada | Sí. Una dirección que responde con los pedidos como datos, y no como página | Un flujo nuevo. Amenaza: la respuesta lleva campos que la pantalla no muestra, y el dueño del teléfono los lee |
| Almacén | Sí. El teléfono guarda la sesión y quizá los últimos pedidos | Amenaza: quien encuentra un teléfono perdido lee los precios, y el dueño no tiene forma de terminar esa sesión |
| Persona o socio | Sí, si hay notificaciones: un servicio de otra empresa lleva el texto al teléfono | Amenaza: "Order 3: 48000 cents" pasa por ese servicio y aparece en una pantalla bloqueada |

Dos requisitos salen antes de cualquier código: "una persona puede terminar, desde otro dispositivo, la sesión de un teléfono perdido" y "una notificación dice que un pedido cambió, y nunca el precio". El segundo es una frase hoy. Después del lanzamiento, es un cambio en una aplicación que la gente ya instaló.

## Errores comunes

Preguntar cuando el código ya está listo: la respuesta será "ya es tarde". Abrir el modelo entero en cada cambio: la gente deja de preguntar. Olvidar lo que se va: cuando se quita una función, quita también su flujo, su clave y sus amenazas. Creer que existe un modelo completo: ahora vas a medir lo contrario.

## Seguridad

La comparación de abajo es una forma de aprender, y no una carrera. En un equipo real, una amenaza que nadie vio es una pregunta para el proceso, "¿qué pregunta no hicimos?", y nunca una búsqueda de culpables. La gente con miedo esconde lo que encuentra.

## Actividad guiada

1. La propuesta es: "un proveedor puede invitar a colegas de la misma empresa, con un enlace que el portal envía por correo". Haz las tres preguntas y añade a tu modelo el flujo nuevo, al menos tres amenazas y dos requisitos.
2. Ahora abre la lista. El comando de abajo muestra los 22 fallos. Para cada uno, escribe "sí" si tu modelo tiene esa amenaza y señala ese lugar, "en parte" si tiene la amenaza pero por otro camino, o "no". Si un nombre no está claro, busca su marca en `stockgate/0.1`.
3. Para cada "no", escribe qué pregunta lo habría encontrado. ¿Hay algo en tu modelo que no está en la lista?

```bash
python -c "import json; print(*(f['module'] + ' ' + f['id'] for f in json.load(open('../application-security-study-guide/stockgate/flaws.json'))), sep='\n')"
```

Compara con la [respuesta](../answers/README.es.md#mantener-el-modelo-al-día) y guarda el archivo: cada uno de los próximos módulos resuelve algunas de sus filas.

## Resumen

En cada cambio, pregunta si hay una entrada nueva, un almacén nuevo o una persona o socio nuevo. Si lo hay, modela solo esa parte, en el mismo pull request. Un modelo no encuentra todos los fallos. Te dice dónde mirar, y cada fallo que se le escapó te da una pregunta mejor.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Requisitos de seguridad](../security-requirements/README.es.md)

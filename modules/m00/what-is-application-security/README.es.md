# Qué es la seguridad de aplicaciones

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Diferenciar fallo, amenaza y riesgo con un ejemplo de cada uno

## Prerrequisitos

Leer Python sencillo y saber qué son una petición y una base de datos. No hace falta instalar nada para esta lección.

## Conceptos

Una prueba común pregunta: "¿el programa hace lo que debería?". La seguridad de aplicaciones hace una segunda pregunta: "¿qué más hace, cuando alguien quiere que lo haga?". La persona del otro lado puede ser curiosa, deshonesta o solo distraída, y envía peticiones que ningún formulario tuyo enviaría.

Tres palabras suelen mezclarse. Sepáralas, porque cada una pide una respuesta distinta:

| Palabra | Qué es | Pregunta |
|---|---|---|
| Fallo | Un punto débil del sistema: algo que permite y no debería | ¿Qué corregimos? |
| Amenaza | Algo malo que alguien podría hacer o causar | ¿Qué tememos? |
| Riesgo | La probabilidad de la amenaza, junto con el tamaño del daño | ¿Qué corregimos primero? |

El fallo está en tu código o en tu configuración, así que puedes quitarlo. La amenaza está en el mundo: el proveedor deshonesto existe aunque tu código sea perfecto. El riesgo depende de ambos y de lo que guarda el sistema. El mismo fallo es pequeño en una lista de días festivos y grave en una lista de salarios.

No existe "seguro" como estado final. Lo que puedes decir con honestidad es qué ataques probaste, en qué versión, y que dejaron de funcionar.

## Ejemplos

Un portal tiene una página con el teléfono de todas las personas. Solo los empleados tienen el enlace en el menú. Este es el código de la página, resumido:

```python
@router.get("/staff/people")
def staff_people(db, person):
    return db.execute("SELECT name, company, phone FROM people").fetchall()
```

Léelo y responde antes de seguir: ¿cuál es el fallo, cuál es una amenaza y qué decide el riesgo?

## Resultados esperados

- **Fallo:** la función recibe `person` y nunca comprueba quién es. Cualquier persona que inicie sesión recibe la lista. El menú solo esconde la dirección.
- **Amenaza:** un proveedor escribe la dirección y copia los teléfonos de los competidores.
- **Riesgo:** el ataque es fácil, porque basta una dirección. El daño depende de los datos: aquí, datos personales de socios. Fácil y dañino a la vez, va cerca del principio de la lista.

Este fallo es real. Está plantado en el proyecto de esta guía, y lo demostrarás y lo corregirás antes del final de este módulo.

## Errores comunes

"Somos demasiado pequeños para sufrir un ataque": muchos ataques son automáticos y no eligen por tamaño. "La página no tiene enlace, así que nadie la encuentra": una dirección se puede adivinar, compartir o leer en el historial de un navegador. "Usamos un framework famoso": ayuda, pero no sabe que un proveedor no puede ver los teléfonos de los demás. Esa regla es tuya.

## Seguridad

Esta guía muestra ataques solo para demostrar que un fallo es real y que su corrección funciona. Todo ocurre en tu propio equipo, contra un portal hecho para eso. La próxima lección explica por qué ese límite no es un detalle.

## Actividad guiada

Di si cada frase describe un fallo, una amenaza o un riesgo. Una de ellas mezcla dos cosas: sepárala.

1. Un exempleado quiere borrar los pedidos de la empresa.
2. El inicio de sesión acepta cualquier cantidad de contraseñas incorrectas.
3. Es probable que alguien cambie un precio después de la aprobación, y cada caso costaría miles.
4. La página de error muestra la consulta SQL, y un visitante podría usarla para preparar un ataque.

Después, piensa en un programa que escribiste o que usas y escribe un fallo, una amenaza y un riesgo de él. Compara con la [respuesta](../answers/README.es.md#qué-es-la-seguridad-de-aplicaciones).

## Resumen

Fallo es lo que el sistema permite y no debería. Amenaza es lo que alguien podría hacer. El riesgo une probabilidad y daño y da el orden del trabajo. La seguridad nunca está terminada: di qué probaste y qué dejó de funcionar.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Siguiente: Permiso y límites](../permission-and-limits/README.es.md)

# Simulacro de entrevista Junior

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

**Dificultad:** básica · 30 minutos

Usa un reloj y responde en voz alta. No abras las respuestas antes del final. Suma un punto por cada línea de la rúbrica que cubriste.

## Contexto

Te postulaste a un puesto de backend junior en una empresa con un sistema para clínicas veterinarias, escrito en Python con una base de datos SQL. Dos personas hablan contigo: quien lidera el equipo y alguien de desarrollo. No esperan que lo sepas todo. Quieren escuchar cómo piensas, cuándo haces una pregunta y qué haces cuando no sabes. Puedes usar papel.

## Etapa 1: Un fallo que encontraste y corregiste

**6 minutos**

Cuéntanos sobre un fallo de seguridad que encontraste y corregiste. Puede ser de un proyecto de estudio. Explícalo de modo que una persona que no programa entienda el daño, y después dile a quien desarrolla qué cambiaste y cómo sabes que funciona.

## Etapa 2: Lee esta función

**10 minutos**

Esta función borra una foto de una mascota. El dueño de la mascota la usa con un enlace en la página. `person` viene de la sesión y tiene el número del cliente. Léela en voz alta, di qué te preocupa y qué repararías primero.

```python
@app.get("/pets/{pet_id}/photos/delete")
def delete_photo(pet_id: int, file: str, person: LoggedIn, db: Database):
    pet = db.execute(f"SELECT * FROM pets WHERE id = {pet_id}").fetchone()
    if pet is None:
        raise HTTPException(404, "No such pet")
    os.remove(f"photos/{pet_id}/{file}")
    db.execute(f"DELETE FROM photos WHERE pet = {pet_id} AND file = '{file}'")
    return {"deleted": file, "pet": dict(pet)}
```

## Etapa 3: "Alguien entró en mi cuenta"

**8 minutos**

Es tu tercera semana. Una clínica llama: "alguien entró en nuestra cuenta anoche y cambió citas". Quien lidera el equipo está en un avión hasta la tarde, y otra persona de desarrollo está en su escritorio. ¿Qué haces en la primera hora, y qué le dices a la clínica?

## Etapa 4: "La página ya lo comprueba"

**6 minutos**

Un colega dice: "la página solo acepta un peso entre 1 y 100 kilos, así que el servidor no necesita comprobarlo otra vez". El peso decide la dosis de un medicamento. ¿Cómo respondes, y qué pruebas escribes?

---

[Guía](../../../docs/localized/README.es.md) · [Respuestas](../../../interviews/mocks/junior/answers/README.es.md)

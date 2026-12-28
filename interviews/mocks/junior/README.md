# Junior Mock Interview

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

**Difficulty:** foundational · 30 minutes

Use a clock and answer aloud. Do not open the answers before the end. Give one point for each line of the rubric that you covered.

## Context

You are a candidate for a junior backend position in a company with a system for veterinary clinics, written in Python with a SQL database. Two people talk to you: the person who leads the team and a developer. They do not expect you to know everything. They want to hear how you think, when you ask a question and what you do when you do not know. You may use paper.

## Stage 1: A flaw that you found and fixed

**6 minutes**

Tell us about one security flaw that you found and fixed. It may be from a study project. Explain it so that a person who does not program understands the damage, and then tell the developer what you changed and how you know that it works.

## Stage 2: Read this function

**10 minutes**

This function deletes a photo of a pet. The owner of a pet uses it with a link in the page. `person` comes from the session and has the number of the client. Read it aloud, tell us what worries you and say what you would repair first.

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

## Stage 3: "Someone entered my account"

**8 minutes**

It is your third week. A clinic calls: "someone entered our account last night and changed appointments". The person who leads the team is on a plane until the afternoon, and another developer is at their desk. What do you do in the first hour, and what do you say to the clinic?

## Stage 4: "The page already checks it"

**6 minutes**

A colleague says: "the page only accepts a weight between 1 and 100 kilos, so the server does not need to check it again". The weight decides the dose of a medicine. How do you answer, and which tests do you write?

---

[Guide](../../../README.md) · [Answers](../../../interviews/mocks/junior/answers/README.md)

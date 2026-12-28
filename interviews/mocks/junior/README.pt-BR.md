# Simulado de entrevista Junior

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

**Dificuldade:** fundamental · 30 minutos

Use um relógio e responda em voz alta. Não abra as respostas antes do fim. Dê um ponto para cada linha da rubrica que você cobriu.

## Contexto

Você se candidatou a uma vaga de backend junior em uma empresa com um sistema para clínicas veterinárias, escrito em Python com um banco de dados SQL. Duas pessoas conversam com você: quem lidera a equipe e alguém do desenvolvimento. Elas não esperam que você saiba tudo. Querem ouvir como você pensa, quando faz uma pergunta e o que faz quando não sabe. Você pode usar papel.

## Etapa 1: Uma falha que você encontrou e corrigiu

**6 minutos**

Conte sobre uma falha de segurança que você encontrou e corrigiu. Pode ser de um projeto de estudo. Explique de um jeito que uma pessoa que não programa entenda o dano, e depois diga a quem desenvolve o que você mudou e como sabe que funciona.

## Etapa 2: Leia esta função

**10 minutos**

Esta função apaga uma foto de um animal. O dono do animal a usa por um link na página. `person` vem da sessão e tem o número do cliente. Leia em voz alta, diga o que preocupa você e o que consertaria primeiro.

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

## Etapa 3: "Alguém entrou na minha conta"

**8 minutos**

É a sua terceira semana. Uma clínica liga: "alguém entrou na nossa conta ontem à noite e mudou consultas". Quem lidera a equipe está em um avião até a tarde, e outra pessoa do desenvolvimento está na mesa dela. O que você faz na primeira hora, e o que diz para a clínica?

## Etapa 4: "A página já verifica"

**6 minutos**

Um colega diz: "a página só aceita um peso entre 1 e 100 quilos, então o servidor não precisa verificar de novo". O peso decide a dose de um remédio. Como você responde, e quais testes escreve?

---

[Guia](../../../docs/localized/README.pt-BR.md) · [Respostas](../../../interviews/mocks/junior/answers/README.pt-BR.md)

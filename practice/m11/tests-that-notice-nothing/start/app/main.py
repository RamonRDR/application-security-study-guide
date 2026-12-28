"""The records of an animal clinic. This file belongs to an exercise that is wrong on purpose."""
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

# Practice tokens: the name of the person is the token. A client owns animals, and the other roles work in the clinic.
ROLES = {"vera": "vet", "remo": "reception", "inga": "intern", "carl": "client", "dora": "client"}


class Treatment(BaseModel):
    text: str = Field(min_length=1, max_length=200)


def create_app() -> FastAPI:
    app = FastAPI()
    animals = {1: {"id": 1, "name": "Pipa", "owner": "carl"}, 2: {"id": 2, "name": "Bolt", "owner": "dora"}}
    treatments: dict[int, list[str]] = {1: ["Vaccine"], 2: ["Broken leg"]}

    def person_of(authorization: Annotated[str, Header()] = "") -> str:
        person = authorization.removeprefix("Bearer ")
        if person not in ROLES:
            raise HTTPException(401, "Log in first")
        return person

    Person = Annotated[str, Depends(person_of)]

    def may_see(person: str, animal: dict) -> bool:
        return ROLES[person] in ("vet", "reception", "intern") or animal["owner"] == person

    def animal_for(number: int, person: str) -> dict:
        animal = animals.get(number)
        if animal is None or not may_see(person, animal):
            raise HTTPException(404, "Unknown animal")
        return animal

    @app.get("/animals")
    def list_animals(person: Person) -> list[dict]:
        return [animal for animal in animals.values() if may_see(person, animal)]

    @app.get("/animals/{number}")
    def show_animal(number: int, person: Person) -> dict:
        return {**animal_for(number, person), "treatments": treatments[number]}

    @app.post("/animals/{number}/treatments", status_code=201)
    def add_treatment(number: int, new: Treatment, person: Person) -> dict:
        animal_for(number, person)
        if ROLES[person] != "vet":
            raise HTTPException(403, "Only a vet writes treatments")
        treatments[number].append(new.text)
        return {"treatments": treatments[number]}

    return app

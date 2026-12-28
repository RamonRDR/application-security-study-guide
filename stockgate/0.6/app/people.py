"""The profile of each person and the page of the staff."""
import re
from typing import Annotated

from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, Response

from app.access import Person
from app.database import Database
from app.pages import go_to, pages

PHONE = re.compile(r"[0-9][0-9 -]{2,18}[0-9]")
router = APIRouter()


def read_greeting(text: str, company: str) -> str:
    """The only thing that a greeting can do is to show the company."""
    return text.replace("{{ company }}", company)


@router.get("/profile", response_class=HTMLResponse)
def profile(request: Request, person: Person) -> Response:
    greeting = read_greeting(person["greeting"], person["company"])
    return pages.TemplateResponse(request, "profile.html", {"person": person, "greeting": greeting})


@router.post("/profile")
def change_profile(db: Database, person: Person, phone: Annotated[str, Form()],
                   greeting: Annotated[str, Form(max_length=200)]) -> Response:
    """These are the two fields that a person may change. Any other one in the form is ignored."""
    if not PHONE.fullmatch(phone):
        raise HTTPException(422, "The phone has digits, spaces and hyphens, such as 555-0100")
    db.execute("UPDATE people SET phone = ?, greeting = ? WHERE id = ?", (phone, greeting, person["id"]))
    return go_to("/profile")


@router.get("/staff/people", response_class=HTMLResponse)
def staff_people(request: Request, db: Database, person: Person) -> Response:
    people = db.execute("SELECT name, company, role, phone FROM people ORDER BY name").fetchall()
    return pages.TemplateResponse(request, "people.html", {"person": person, "people": people})

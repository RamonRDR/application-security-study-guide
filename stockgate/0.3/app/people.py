"""The profile of each person and the page of the staff."""
import re

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse, Response

from app.access import Database, Person
from app.pages import go_to, pages

PHONE = re.compile(r"[0-9][0-9 -]{2,18}[0-9]")
LONGEST_GREETING = 200
router = APIRouter()


def read_greeting(text: str, company: str) -> str:
    """The only thing that a greeting can do is to show the company."""
    return text.replace("{{ company }}", company)


@router.get("/profile", response_class=HTMLResponse)
def profile(request: Request, person: Person) -> Response:
    greeting = read_greeting(person["greeting"], person["company"])
    return pages.TemplateResponse(request, "profile.html", {"person": person, "greeting": greeting})


@router.post("/profile")
async def change_profile(request: Request, db: Database, person: Person) -> Response:
    form = await request.form()
    if "phone" in form and not PHONE.fullmatch(str(form["phone"])):
        raise HTTPException(422, "The phone has digits, spaces and hyphens, such as 555-0100")
    if len(str(form.get("greeting", ""))) > LONGEST_GREETING:
        raise HTTPException(422, "The greeting is too long")
    # PLANTED FLAW: role-changed-by-the-profile (it accepts every column that the form sends)
    for column in ("company", "role", "phone", "greeting"):
        if column in form:
            db.execute(f"UPDATE people SET {column} = ? WHERE id = ?", (str(form[column]), person["id"]))
    return go_to("/profile")


@router.get("/staff/people", response_class=HTMLResponse)
def staff_people(request: Request, db: Database, person: Person) -> Response:
    # PLANTED FLAW: staff-page-open-to-suppliers (the menu hides the link, and nothing else checks)
    people = db.execute("SELECT name, company, role, phone FROM people ORDER BY name").fetchall()
    return pages.TemplateResponse(request, "people.html", {"person": person, "people": people})

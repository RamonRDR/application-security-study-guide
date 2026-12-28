"""The profile of each person and the page of the staff."""
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, Response
from jinja2.sandbox import SandboxedEnvironment

from app.access import Database, Person
from app.pages import go_to, pages

router = APIRouter()


@router.get("/profile", response_class=HTMLResponse)
def profile(request: Request, person: Person) -> Response:
    # PLANTED FLAW: greeting-runs-as-a-template
    # The sandbox is not the fix. It only keeps the practice away from the rest of your machine.
    greeting = SandboxedEnvironment(autoescape=True).from_string(person["greeting"]).render(company=person["company"])
    return pages.TemplateResponse(request, "profile.html", {"person": person, "greeting": greeting})


@router.post("/profile")
async def change_profile(request: Request, db: Database, person: Person) -> Response:
    form = await request.form()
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

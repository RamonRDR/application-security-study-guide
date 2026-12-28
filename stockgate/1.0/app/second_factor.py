"""The pages that turn the second factor on and off."""
from typing import Annotated

from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, Response

from app.access import Person
from app.codes import new_secret, use_code
from app.database import Database
from app.events import record
from app.limits import count_try, forget_tries
from app.pages import go_to, pages

router = APIRouter(prefix="/second-factor")


@router.get("", response_class=HTMLResponse)
def second_factor_page(request: Request, person: Person) -> Response:
    return pages.TemplateResponse(request, "second_factor.html", {"person": person})


@router.post("/start", response_class=HTMLResponse)
def start(request: Request, db: Database, person: Person) -> Response:
    """Show a new secret once. It has no effect until the person proves that the phone has it."""
    if person["second_factor"]:
        raise HTTPException(409, "It is already on. Turn it off first")
    secret = new_secret()
    db.execute("UPDATE people SET new_second_factor = ? WHERE id = ?", (secret, person["id"]))
    return pages.TemplateResponse(request, "second_factor.html", {"person": person, "secret": secret},
                                  headers={"Cache-Control": "no-store"})


@router.post("/on")
def turn_on(request: Request, db: Database, person: Person, code: Annotated[str, Form(max_length=10)]) -> Response:
    if not person["new_second_factor"]:
        raise HTTPException(409, "Start again to receive a secret")
    check_code(request, db, person, person["new_second_factor"], code)
    db.execute("UPDATE people SET second_factor = new_second_factor, new_second_factor = NULL WHERE id = ?",
               (person["id"],))
    record(request, "second_factor_on")
    return go_to("/second-factor")


@router.post("/off")
def turn_off(request: Request, db: Database, person: Person, code: Annotated[str, Form(max_length=10)]) -> Response:
    """A stolen session is not enough to remove the protection."""
    if not person["second_factor"]:
        raise HTTPException(409, "It is already off")
    check_code(request, db, person, person["second_factor"], code)
    db.execute("UPDATE people SET second_factor = NULL WHERE id = ?", (person["id"],))
    record(request, "second_factor_off")
    return go_to("/second-factor")


def check_code(request: Request, db: Database, person: Person, secret: str, code: str) -> None:
    count_try(db, request, "code of " + person["name"])
    if not use_code(db, person["id"], secret, code):
        raise HTTPException(400, "Wrong code")
    forget_tries(db, request, "code of " + person["name"])

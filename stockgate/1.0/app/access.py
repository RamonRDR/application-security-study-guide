"""Login, logout and password reset."""
import secrets
import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, Response

from app import clock, sessions
from app.codes import use_code
from app.database import Database
from app.events import delete_old as delete_old_events
from app.events import record
from app.limits import PASSWORDS, count_try, forget_tries
from app.pages import go_to, pages
from app.passwords import check_password, hash_password, is_old, problem_with
from app.retention import delete_old

RESET_LASTS = 15 * 60
router = APIRouter()


def current_person(request: Request) -> sqlite3.Row:
    """The person that policy.py already accepted for this address."""
    person: sqlite3.Row = request.state.person
    return person


Person = Annotated[sqlite3.Row, Depends(current_person)]


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request) -> Response:
    return pages.TemplateResponse(request, "login.html")


@router.post("/login")
def login(request: Request, db: Database, name: Annotated[str, Form(max_length=100)],
          password: Annotated[str, Form(max_length=1000)], code: Annotated[str, Form(max_length=10)] = "") -> Response:
    person = db.execute("SELECT * FROM people WHERE name = ?", (name,)).fetchone()
    # People sometimes type the password in the field of the name, so the log only receives a name that exists.
    request.state.tried = person["name"] if person else "a name that does not exist"
    count_try(db, request, name)
    with PASSWORDS.one():
        right = check_password(password, person["password"] if person else None)
    # One answer for every mistake, so that nobody learns which part was right.
    if not right or person is None or (
            person["second_factor"] and not use_code(db, person["id"], person["second_factor"], code)):
        raise HTTPException(401, "Wrong name, password or code")
    if is_old(person["password"]):
        # Only now the portal knows the password, so this is the moment to store it in the new way.
        db.execute("UPDATE people SET password = ? WHERE id = ?", (hash_password(password), person["id"]))
    delete_old(db)
    delete_old_events(request.app.state.folder)
    record(request, "login_accepted", person["name"])
    forget_tries(db, request, name)
    response = go_to("/orders")
    sessions.start(db, request, response, person["id"])
    return response


@router.post("/logout")
def logout(request: Request, db: Database) -> Response:
    sessions.end(db, request)
    response = go_to("/login")
    response.delete_cookie(sessions.COOKIE)
    return response


@router.post("/logout/everywhere")
def logout_everywhere(request: Request, db: Database, person: Person) -> Response:
    sessions.end_all(db, person["id"])
    record(request, "sessions_ended")
    response = go_to("/login")
    response.delete_cookie(sessions.COOKIE)
    return response


@router.get("/forgot", response_class=HTMLResponse)
def forgot_page(request: Request) -> Response:
    return pages.TemplateResponse(request, "forgot.html")


@router.post("/forgot")
def forgot(request: Request, db: Database, name: Annotated[str, Form(max_length=100)]) -> Response:
    # Without a limit, anyone could fill the mailbox of another person.
    count_try(db, request, "reset of " + name)
    person = db.execute("SELECT * FROM people WHERE name = ?", (name,)).fetchone()
    if person is not None:
        record(request, "reset_asked", person["name"])
        code = secrets.token_urlsafe(32)
        db.execute("DELETE FROM reset_codes WHERE person = ?", (person["id"],))
        db.execute("INSERT INTO reset_codes (code, person, expires) VALUES (?, ?, ?)",
                   (sessions.hash_token(code), person["id"], clock.now() + RESET_LASTS))
        db.execute("INSERT INTO mail (person, text, at) VALUES (?, ?, ?)",
                   (person["id"], f"Your reset code is {code}", clock.now()))
    # The answer is the same for a name that does not exist.
    return go_to("/reset")


@router.get("/reset", response_class=HTMLResponse)
def reset_page(request: Request) -> Response:
    return pages.TemplateResponse(request, "reset.html")


@router.post("/reset")
def reset(request: Request, db: Database, code: Annotated[str, Form(max_length=100)],
          password: Annotated[str, Form(max_length=1000)]) -> Response:
    # Deleting and reading in one command: two requests at the same time cannot use the same code.
    found = db.execute("DELETE FROM reset_codes WHERE code = ? AND expires > ? RETURNING person",
                       (sessions.hash_token(code), clock.now())).fetchone()
    if found is None:
        raise HTTPException(400, "Unknown or expired code")
    person = db.execute("SELECT * FROM people WHERE id = ?", (found["person"],)).fetchone()
    problem = problem_with(password, person["name"])
    if problem is not None:
        # An error saves nothing, so the code still works for another password.
        raise HTTPException(422, problem)
    with PASSWORDS.one():
        new = hash_password(password)
    db.execute("UPDATE people SET password = ? WHERE id = ?", (new, person["id"]))
    db.execute("INSERT INTO mail (person, text, at) VALUES (?, ?, ?)",
               (person["id"], "Your password was changed", clock.now()))
    # Whoever was inside with the old password goes out.
    sessions.end_all(db, person["id"])
    record(request, "password_changed", person["name"])
    return go_to("/login")


@router.get("/mail", response_class=HTMLResponse)
def mail(request: Request, db: Database, person: Person) -> Response:
    """The practice mailbox: the portal sends no real email."""
    letters = db.execute("SELECT text FROM mail WHERE person = ? ORDER BY id", (person["id"],)).fetchall()
    return pages.TemplateResponse(request, "mail.html", {"person": person, "letters": letters})

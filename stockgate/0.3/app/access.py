"""Login, logout and password reset."""
import secrets
import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, Response

from app import clock, sessions
from app.codes import use_code
from app.database import database, hash_password
from app.limits import count_try, forget_tries
from app.pages import go_to, pages
from app.passwords import problem_with

RESET_LASTS = 15 * 60
Database = Annotated[sqlite3.Connection, Depends(database, scope="function")]
router = APIRouter()


def current_person(request: Request, db: Database) -> sqlite3.Row:
    person = sessions.find_person(db, request)
    if person is None:
        raise HTTPException(401, "Log in first")
    return person


Person = Annotated[sqlite3.Row, Depends(current_person)]


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request) -> Response:
    return pages.TemplateResponse(request, "login.html")


@router.post("/login")
def login(request: Request, db: Database, name: Annotated[str, Form(max_length=100)],
          password: Annotated[str, Form()], code: Annotated[str, Form(max_length=10)] = "") -> Response:
    count_try(db, request, name)
    person = db.execute("SELECT * FROM people WHERE name = ? AND password = ?",
                        (name, hash_password(password))).fetchone()
    # One answer for every mistake, so that nobody learns which part was right.
    if person is None or (person["second_factor"] and not use_code(db, person["id"], person["second_factor"], code)):
        raise HTTPException(401, "Wrong name, password or code")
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
def logout_everywhere(db: Database, person: Person) -> Response:
    sessions.end_all(db, person["id"])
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
        code = secrets.token_urlsafe(32)
        db.execute("DELETE FROM reset_codes WHERE person = ?", (person["id"],))
        db.execute("INSERT INTO reset_codes (code, person, expires) VALUES (?, ?, ?)",
                   (sessions.hash_token(code), person["id"], clock.now() + RESET_LASTS))
        db.execute("INSERT INTO mail (person, text) VALUES (?, ?)", (person["id"], f"Your reset code is {code}"))
    # The answer is the same for a name that does not exist.
    return go_to("/reset")


@router.get("/reset", response_class=HTMLResponse)
def reset_page(request: Request) -> Response:
    return pages.TemplateResponse(request, "reset.html")


@router.post("/reset")
def reset(db: Database, code: Annotated[str, Form(max_length=100)], password: Annotated[str, Form()]) -> Response:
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
    db.execute("UPDATE people SET password = ? WHERE id = ?", (hash_password(password), person["id"]))
    db.execute("INSERT INTO mail (person, text) VALUES (?, ?)", (person["id"], "Your password was changed"))
    # Whoever was inside with the old password goes out.
    sessions.end_all(db, person["id"])
    return go_to("/login")


@router.get("/mail", response_class=HTMLResponse)
def mail(request: Request, db: Database, person: Person) -> Response:
    """The practice mailbox: the portal sends no real email."""
    letters = db.execute("SELECT text FROM mail WHERE person = ? ORDER BY id", (person["id"],)).fetchall()
    return pages.TemplateResponse(request, "mail.html", {"person": person, "letters": letters})

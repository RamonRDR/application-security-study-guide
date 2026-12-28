"""Login, session and password reset."""
import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, Response

from app.database import database, hash_password
from app.pages import go_to, pages

COOKIE = "stockgate_session"
Database = Annotated[sqlite3.Connection, Depends(database, scope="function")]
router = APIRouter()


def current_person(request: Request, db: Database) -> sqlite3.Row:
    person: sqlite3.Row | None = db.execute(
        "SELECT people.* FROM sessions JOIN people ON people.id = sessions.person WHERE sessions.id = ?",
        (request.cookies.get(COOKIE, ""),),
    ).fetchone()
    if person is None:
        raise HTTPException(401, "Log in first")
    return person


Person = Annotated[sqlite3.Row, Depends(current_person)]


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request) -> Response:
    return pages.TemplateResponse(request, "login.html")


@router.post("/login")
def login(db: Database, name: Annotated[str, Form()], password: Annotated[str, Form()]) -> Response:
    # PLANTED FLAW: unlimited-password-guesses
    person = db.execute("SELECT * FROM people WHERE name = ? AND password = ?",
                        (name, hash_password(password))).fetchone()
    if person is None:
        raise HTTPException(401, "Wrong name or password")
    # PLANTED FLAW: predictable-session (SQLite numbers the sessions 1, 2, 3...)
    session = db.execute("INSERT INTO sessions (person) VALUES (?)", (person["id"],)).lastrowid
    response = go_to("/orders")
    # PLANTED FLAW: cookie-readable-by-scripts
    response.set_cookie(COOKIE, str(session))
    return response


@router.post("/logout")
def logout() -> Response:
    response = go_to("/login")
    # PLANTED FLAW: session-survives-the-logout (only the browser forgets it)
    response.delete_cookie(COOKIE)
    return response


@router.get("/forgot", response_class=HTMLResponse)
def forgot_page(request: Request) -> Response:
    return pages.TemplateResponse(request, "forgot.html")


@router.post("/forgot")
def forgot(db: Database, name: Annotated[str, Form()]) -> Response:
    person = db.execute("SELECT * FROM people WHERE name = ?", (name,)).fetchone()
    if person is not None:
        # PLANTED FLAW: predictable-reset-code (the codes are also 1, 2, 3...)
        code = db.execute("INSERT INTO reset_codes (person) VALUES (?)", (person["id"],)).lastrowid
        db.execute("INSERT INTO mail (person, text) VALUES (?, ?)", (person["id"], f"Your reset code is {code}"))
    return go_to("/reset")


@router.get("/reset", response_class=HTMLResponse)
def reset_page(request: Request) -> Response:
    return pages.TemplateResponse(request, "reset.html")


@router.post("/reset")
def reset(db: Database, code: Annotated[str, Form()], password: Annotated[str, Form()]) -> Response:
    found = db.execute("SELECT person FROM reset_codes WHERE code = ?", (code,)).fetchone()
    if found is None:
        raise HTTPException(400, "Unknown code")
    db.execute("UPDATE people SET password = ? WHERE id = ?", (hash_password(password), found["person"]))
    db.execute("DELETE FROM reset_codes WHERE person = ?", (found["person"],))
    return go_to("/login")


@router.get("/mail", response_class=HTMLResponse)
def mail(request: Request, db: Database, person: Person) -> Response:
    """The practice mailbox: the portal sends no real email."""
    letters = db.execute("SELECT text FROM mail WHERE person = ? ORDER BY id", (person["id"],)).fetchall()
    return pages.TemplateResponse(request, "mail.html", {"person": person, "letters": letters})

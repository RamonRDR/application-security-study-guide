"""The site of a public library: the login and the loans of a reader."""
import re
import secrets
from typing import Annotated

from fastapi import Cookie, FastAPI, Form
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from jinja2 import Environment

# The card is enough here, so that the exercise stays small. A real library also asks for a password.
CARDS = {"4417": "Marta", "4418": "Jonas"}
HOME = "/loans"
# A path of this site: one slash, then anything except another slash. A browser reads "\" as "/" and ignores tabs.
OUR_PATH = re.compile(r"/(?![/\\])[^\\\x00-\x20\x7f]*")
PAGES = Environment(autoescape=True)
LOGIN = PAGES.from_string("""<!doctype html><title>Rowan Library</title>
<form method="post" action="/login">
<input type="hidden" name="next" value="{{ next }}">
<label>Card <input name="card"></label> <button>Enter</button>
</form>""")
PAGE = PAGES.from_string("""<!doctype html><title>Rowan Library</title>
<h1>{{ title }}</h1><p>{{ name }}</p>""")


def inside(address: str) -> str:
    """The address, when it is a path of this site. Anything else becomes the first page of a reader."""
    return address if OUR_PATH.fullmatch(address) else HOME


def create_app() -> FastAPI:
    app = FastAPI()
    sessions: dict[str, str] = {}

    def page(title: str, address: str, session: str) -> Response:
        """A page for readers. A visitor without a login goes to the login first, and then comes back."""
        if session not in sessions:
            return RedirectResponse("/login?next=" + address, 303)
        return HTMLResponse(PAGE.render(title=title, name=CARDS[sessions[session]]))

    @app.get("/loans")
    def loans(session: Annotated[str, Cookie()] = "") -> Response:
        return page("Your loans", "/loans", session)

    @app.get("/books/{number}")
    def book(number: int, session: Annotated[str, Cookie()] = "") -> Response:
        return page(f"Book {number}", f"/books/{number}", session)

    @app.get("/login")
    def login_page(next: str = HOME, session: Annotated[str, Cookie()] = "") -> Response:
        if session in sessions:
            return RedirectResponse(inside(next), 303)
        return HTMLResponse(LOGIN.render(next=next))

    @app.post("/login")
    def login(card: Annotated[str, Form()], next: Annotated[str, Form()] = HOME) -> Response:
        if card not in CARDS:
            return HTMLResponse(LOGIN.render(next=next), 401)
        session = secrets.token_urlsafe(32)
        sessions[session] = card
        answer = RedirectResponse(inside(next), 303)
        answer.set_cookie("session", session, httponly=True, samesite="lax")
        return answer

    return app

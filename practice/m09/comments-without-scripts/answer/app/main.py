"""One page with the comments about a trail."""
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, Form, HTTPException, Request, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app import database
from app.database import Database
from app.links import is_web_address

HERE = Path(__file__).parent
templates = Jinja2Templates(HERE / "templates")
templates.env.tests["web_address"] = is_web_address
# The second defense. The page loads its own files and nothing else, so a script inside the page does not run.
POLICY = "default-src 'none'; script-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'"


def create_app(folder: Path) -> FastAPI:
    database.prepare(folder)
    app = FastAPI()
    app.state.folder = folder
    app.mount("/static", StaticFiles(directory=HERE / "static"))

    @app.middleware("http")
    async def every_answer_has_the_policy(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        response = await call_next(request)
        response.headers["Content-Security-Policy"] = POLICY
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    @app.get("/", response_class=HTMLResponse)
    def page(request: Request, db: Database) -> Response:
        comments = [dict(row) for row in db.execute("SELECT author, text, link FROM comments ORDER BY id")]
        return templates.TemplateResponse(request, "trail.html", {"comments": comments})

    @app.post("/comments")
    def add(db: Database, author: Annotated[str, Form(min_length=1, max_length=40)],
            text: Annotated[str, Form(min_length=1, max_length=500)],
            link: Annotated[str, Form(max_length=200)] = "") -> Response:
        if link and not is_web_address(link):
            raise HTTPException(422, "The link must begin with http:// or https://")
        db.execute("INSERT INTO comments (author, text, link) VALUES (?, ?, ?)", (author, text, link))
        db.commit()
        return RedirectResponse("/", 303)

    return app

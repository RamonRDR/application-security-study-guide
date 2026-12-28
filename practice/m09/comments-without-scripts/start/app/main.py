"""One page with the comments about a trail. This file has defects on purpose."""
import json
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, Form, Request, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app import database
from app.database import Database

HERE = Path(__file__).parent
templates = Jinja2Templates(HERE / "templates")


def create_app(folder: Path) -> FastAPI:
    database.prepare(folder)
    app = FastAPI()
    app.state.folder = folder
    app.mount("/static", StaticFiles(directory=HERE / "static"))

    @app.get("/", response_class=HTMLResponse)
    def page(request: Request, db: Database) -> Response:
        comments = [dict(row) for row in db.execute("SELECT author, text, link FROM comments ORDER BY id")]
        return templates.TemplateResponse(request, "trail.html", {"comments": comments, "data": json.dumps(comments)})

    @app.post("/comments")
    def add(db: Database, author: Annotated[str, Form(min_length=1, max_length=40)],
            text: Annotated[str, Form(min_length=1, max_length=500)],
            link: Annotated[str, Form(max_length=200)] = "") -> Response:
        db.execute("INSERT INTO comments (author, text, link) VALUES (?, ?, ?)", (author, text, link))
        db.commit()
        return RedirectResponse("/", 303)

    return app

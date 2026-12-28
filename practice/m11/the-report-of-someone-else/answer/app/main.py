"""The reports and the calendar of a music school."""
import secrets
import time
from collections.abc import Callable
from typing import Annotated

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field

from app.cache import Cache

STUDENTS = ("lucia", "pavel")


class Mark(BaseModel):
    student: str
    term: int = Field(ge=1, le=3)
    mark: int = Field(ge=0, le=10)


def two_seconds(what: str) -> None:
    """Every calculation of this old system is slow. This is why the school has a cache."""
    time.sleep(2)


def create_app(calculating: Callable[[str], None] = two_seconds, show: Callable[[str], None] = print) -> FastAPI:
    app = FastAPI()
    cache = Cache()
    marks = {(student, term): [] for student in STUDENTS for term in (1, 2, 3)}
    # Practice tokens, made again at each start and shown in the terminal.
    tokens = {secrets.token_urlsafe(16): person for person in (*STUDENTS, "teacher")}
    for token, person in tokens.items():
        show(f"{person}: {token}")

    def person_of(authorization: str) -> str:
        person = tokens.get(authorization.removeprefix("Bearer "))
        if person is None:
            raise HTTPException(401, "Log in first")
        return person

    # The cache is used inside each function, after the login, by who knows what the answer depends on.
    @app.get("/calendar")
    def calendar(answer: Response, month: Annotated[int, Field(ge=1, le=12)] = 1) -> dict[str, int | str]:
        key = ("calendar", month)
        if cache.get(key) is None:
            calculating("calendar")
            cache.put(key, {"month": month, "concert": f"Day {month + 10}"})
        answer.headers["Cache-Control"] = "public, max-age=60"
        return cache.get(key)

    @app.get("/reports/{term}")
    def report(answer: Response, term: Annotated[int, Field(ge=1, le=3)],
               authorization: Annotated[str, Header()] = "") -> dict[str, str | int | list[int]]:
        person = person_of(authorization)
        if person not in STUDENTS:
            raise HTTPException(404, "Only students have a report")
        key = ("report", person, term)
        if cache.get(key) is None:
            calculating("report")
            cache.put(key, {"student": person, "term": term, "marks": list(marks[person, term])})
        # No browser and no machine on the way keeps a copy.
        answer.headers["Cache-Control"] = "no-store"
        return cache.get(key)

    @app.post("/marks", status_code=201)
    def add_mark(new: Mark, authorization: Annotated[str, Header()] = "") -> Response:
        if person_of(authorization) != "teacher":
            raise HTTPException(403, "Only the teacher writes marks")
        if new.student not in STUDENTS:
            raise HTTPException(422, "Unknown student")
        marks[new.student, new.term].append(new.mark)
        cache.remove(("report", new.student, new.term))
        return JSONResponse({"student": new.student}, 201)

    return app

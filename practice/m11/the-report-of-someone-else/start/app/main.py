"""The reports and the calendar of a music school. This service has defects on purpose."""
import secrets
import time
from collections.abc import Callable
from typing import Annotated

from fastapi import FastAPI, Header, HTTPException, Request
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

    @app.middleware("http")
    async def fast_pages(request: Request, call_next) -> Response:
        """The same page is not calculated twice."""
        if request.method != "GET":
            return await call_next(request)
        kept = cache.get(request.url.path)
        if kept is None:
            answer = await call_next(request)
            body = b"".join([part async for part in answer.body_iterator])
            if answer.status_code != 200:
                return Response(body, answer.status_code, media_type="application/json")
            cache.put(request.url.path, body)
            kept = body
        return Response(kept, media_type="application/json", headers={"Cache-Control": "public, max-age=60"})

    @app.get("/calendar")
    def calendar(month: Annotated[int, Field(ge=1, le=12)] = 1) -> dict[str, int | str]:
        calculating("calendar")
        return {"month": month, "concert": f"Day {month + 10}"}

    @app.get("/reports/{term}")
    def report(term: Annotated[int, Field(ge=1, le=3)], authorization: Annotated[str, Header()] = "") -> dict[str, str | int | list[int]]:
        person = person_of(authorization)
        if person not in STUDENTS:
            raise HTTPException(404, "Only students have a report")
        calculating("report")
        return {"student": person, "term": term, "marks": marks[person, term]}

    @app.post("/marks", status_code=201)
    def add_mark(new: Mark, authorization: Annotated[str, Header()] = "") -> Response:
        if person_of(authorization) != "teacher":
            raise HTTPException(403, "Only the teacher writes marks")
        if new.student not in STUDENTS:
            raise HTTPException(422, "Unknown student")
        marks[new.student, new.term].append(new.mark)
        cache.remove(f"/reports/{new.term}")
        return JSONResponse({"student": new.student}, 201)

    return app

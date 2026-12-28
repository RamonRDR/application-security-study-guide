"""The members of a gym: login, invitations and classes. This service has defects on purpose."""
import hashlib
import secrets
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field

from app import diary


class Login(BaseModel):
    name: str
    password: str = Field(max_length=60)


class NewPassword(BaseModel):
    password: str = Field(min_length=15, max_length=60)


def scramble(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(password.encode(), salt=salt, n=2 ** 12, r=8, p=1)


def create_app(folder: Path = Path("data")) -> FastAPI:
    app = FastAPI()
    folder.mkdir(exist_ok=True)
    salt = secrets.token_bytes(16)
    # Practice accounts. Each start of the service makes them again.
    passwords = {"nadia": scramble("a towel and two weights", salt)}
    tokens: dict[str, str] = {}
    invitations: dict[str, str] = {}

    def person_of(authorization: str) -> str | None:
        return tokens.get(authorization.removeprefix("Bearer "))

    def member(authorization: str) -> str:
        person = person_of(authorization)
        if person is None:
            raise HTTPException(401, "Log in first")
        return person

    @app.middleware("http")
    async def write_diary(request: Request, call_next) -> Response:
        body = await request.body()
        answer = await call_next(request)
        diary.write(folder, request, body, answer.status_code, person_of(request.headers.get("authorization", "")))
        return answer

    @app.exception_handler(RequestValidationError)
    async def wrong_form(request: Request, error: RequestValidationError) -> Response:
        request.state.problems = error.errors()
        return JSONResponse({"detail": "Some field is wrong"}, 422)

    @app.post("/login")
    def login(form: Login) -> dict[str, str]:
        found = passwords.get(form.name, b"")
        if not secrets.compare_digest(found, scramble(form.password, salt)):
            raise HTTPException(401, "Wrong name or password")
        token = secrets.token_urlsafe(32)
        tokens[token] = form.name
        return {"token": token}

    @app.post("/invitations")
    def invite(name: str, authorization: Annotated[str, Header()] = "") -> dict[str, str]:
        member(authorization)
        code = secrets.token_urlsafe(32)
        invitations[code] = name
        return {"link": "/invitations/" + code}

    @app.post("/invitations/{code}")
    def accept(code: str, form: NewPassword) -> dict[str, str]:
        if code not in invitations:
            raise HTTPException(404, "Unknown invitation")
        name = invitations.pop(code)
        passwords[name] = scramble(form.password, salt)
        return {"name": name}

    @app.get("/classes")
    def classes(day: str = "monday", authorization: Annotated[str, Header()] = "") -> dict[str, str]:
        return {"day": day, "class": "Rowing", "member": member(authorization)}

    return app

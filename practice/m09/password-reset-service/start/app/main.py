"""The login of the school. This file is ready. The reset, in app/reset.py, has parts missing on purpose."""
import hashlib
import secrets
import time
from collections.abc import Callable
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from app import database, passwords, reset
from app.database import Database
from app.outbox import Outbox


class Login(BaseModel):
    name: str = Field(max_length=100)
    password: str = Field(max_length=200)


def create_app(folder: Path, clock: Callable[[], float] = time.time, cost: int = 2**14) -> FastAPI:
    """The tests give another clock and a low cost for the hash of the passwords."""
    database.prepare(folder, cost)
    app = FastAPI()
    app.state.folder, app.state.clock, app.state.cost, app.state.outbox = folder, clock, cost, Outbox(folder)
    app.include_router(reset.router)

    @app.post("/login")
    def login(db: Database, body: Login) -> dict[str, str]:
        person = db.execute("SELECT * FROM people WHERE name = ?", (body.name,)).fetchone()
        if person is None or not passwords.matches(body.password, person["password"]):
            raise HTTPException(401, "Wrong name or password")
        token = secrets.token_urlsafe(32)
        db.execute("INSERT INTO sessions (token, person) VALUES (?, ?)", (hashlib.sha256(token.encode()).hexdigest(), person["id"]))
        db.commit()
        return {"session": token}

    @app.get("/me")
    def me(db: Database, authorization: Annotated[str, Header()] = "") -> dict[str, str]:
        token = hashlib.sha256(authorization.removeprefix("Bearer ").encode()).hexdigest()
        person = db.execute("SELECT name FROM people JOIN sessions ON person = people.id WHERE token = ?", (token,)).fetchone()
        if person is None:
            raise HTTPException(401, "Log in first")
        return {"name": person["name"]}

    return app

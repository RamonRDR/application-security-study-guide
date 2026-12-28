"""The accounts of a savings bank, with a login in two steps."""
import hashlib
import secrets
from collections.abc import Callable
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

SALT = secrets.token_bytes(16)
TRIES = 3


def scramble(password: str) -> bytes:
    return hashlib.scrypt(password.encode(), salt=SALT, n=2 ** 12, r=8, p=1)


# Practice accounts, made again at each start. Otto did not turn on the second step.
PASSWORDS = {"ines": scramble("four boats at noon"), "rui": scramble("a kite over the hill"), "otto": scramble("seven slow trains")}
TWO_STEPS = {"ines", "rui"}


class Login(BaseModel):
    person: str
    password: str = Field(max_length=100)


class Code(BaseModel):
    code: str


class Email(BaseModel):
    email: str = Field(max_length=100)


def print_code(person: str, code: str) -> None:
    print(f"Message to the phone of {person}: {code}", flush=True)


def create_app(send: Callable[[str, str], None] = print_code) -> FastAPI:
    app = FastAPI()
    # Two places for two different things. A half login is not a session, so no function can take it for one.
    sessions: dict[str, str] = {}
    waiting: dict[str, dict[str, str]] = {}
    tries: dict[str, int] = {}
    emails = {person: person + "@bank.example" for person in PASSWORDS}

    def token_of(authorization: Annotated[str, Header()] = "") -> str:
        return authorization.removeprefix("Bearer ")

    Token = Annotated[str, Depends(token_of)]

    def person_of(token: Token) -> str:
        if token not in sessions:
            raise HTTPException(401, "Log in first")
        return sessions[token]

    Person = Annotated[str, Depends(person_of)]

    def start_session(person: str) -> dict[str, str]:
        token = secrets.token_urlsafe(32)
        sessions[token] = person
        return {"token": token, "next": "done"}

    @app.post("/login")
    def login(form: Login) -> dict[str, str]:
        if not secrets.compare_digest(PASSWORDS.get(form.person, b""), scramble(form.password)):
            raise HTTPException(401, "Wrong name or password")
        if form.person not in TWO_STEPS:
            return start_session(form.person)
        token, code = secrets.token_urlsafe(32), f"{secrets.randbelow(10 ** 6):06}"
        waiting[token], tries[token] = {"person": form.person, "code": code}, 0
        send(form.person, code)
        return {"token": token, "next": "code"}

    @app.post("/login/code")
    def second_step(form: Code, token: Token) -> dict[str, str]:
        if token not in waiting:
            raise HTTPException(401, "Log in first")
        # The person and the code come from the first step, and never from this request.
        half = waiting[token]
        tries[token] += 1
        right = secrets.compare_digest(half["code"].encode(), form.code.encode())
        if right or tries[token] == TRIES:
            del waiting[token], tries[token]
        if not right:
            raise HTTPException(401, "Wrong code")
        return start_session(half["person"])

    @app.get("/account")
    def account(person: Person) -> dict[str, str | int]:
        return {"person": person, "email": emails[person], "balance": 125000}

    @app.get("/movements")
    def movements(person: Person) -> list[dict[str, str | int]]:
        return [{"person": person, "text": "Salary", "amount": 210000}]

    @app.post("/email")
    def change_email(form: Email, person: Person) -> dict[str, str]:
        emails[person] = form.email
        return {"email": form.email}

    return app

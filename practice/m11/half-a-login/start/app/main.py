"""The accounts of a savings bank, with a login in two steps. This service has defects on purpose."""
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
    person: str
    code: str


class Email(BaseModel):
    email: str = Field(max_length=100)


def print_code(person: str, code: str) -> None:
    print(f"Message to the phone of {person}: {code}", flush=True)


def create_app(send: Callable[[str, str], None] = print_code) -> FastAPI:
    app = FastAPI()
    sessions: dict[str, dict[str, str | int | bool]] = {}
    codes: dict[str, str] = {}
    emails = {person: person + "@bank.example" for person in PASSWORDS}

    def session_of(authorization: Annotated[str, Header()] = "") -> dict[str, str | int | bool]:
        session = sessions.get(authorization.removeprefix("Bearer "))
        if session is None:
            raise HTTPException(401, "Log in first")
        return session

    Session = Annotated[dict[str, str | int | bool], Depends(session_of)]

    @app.post("/login")
    def login(form: Login) -> dict[str, str]:
        if not secrets.compare_digest(PASSWORDS.get(form.person, b""), scramble(form.password)):
            raise HTTPException(401, "Wrong name or password")
        token = secrets.token_urlsafe(32)
        complete = form.person not in TWO_STEPS
        sessions[token] = {"person": form.person, "complete": complete, "tries": 0}
        if not complete:
            codes[form.person] = f"{secrets.randbelow(10 ** 6):06}"
            send(form.person, codes[form.person])
        return {"token": token, "next": "done" if complete else "code"}

    @app.post("/login/code")
    def second_step(form: Code, session: Session, authorization: Annotated[str, Header()] = "") -> dict[str, str]:
        token = authorization.removeprefix("Bearer ")
        session["tries"] = int(session["tries"]) + 1
        if not secrets.compare_digest(codes.get(form.person, "").encode(), form.code.encode()) or not form.code:
            if session["tries"] == TRIES:
                del sessions[token]
            raise HTTPException(401, "Wrong code")
        del codes[form.person]
        session["complete"] = True
        return {"token": token, "next": "done"}

    @app.get("/account")
    def account(session: Session) -> dict[str, str | int]:
        if not session["complete"]:
            raise HTTPException(401, "Type the code first")
        person = str(session["person"])
        return {"person": person, "email": emails[person], "balance": 125000}

    @app.get("/movements")
    def movements(session: Session) -> list[dict[str, str | int]]:
        return [{"person": str(session["person"]), "text": "Salary", "amount": 210000}]

    @app.post("/email")
    def change_email(form: Email, session: Session) -> dict[str, str]:
        emails[str(session["person"])] = form.email
        return {"email": form.email}

    return app

"""The club: profiles, points and keys."""
import secrets
import sqlite3
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from app import database, events
from app.access import Asking, Who, find, hashed
from app.database import Database


class Switch(BaseModel):
    member: int


class Gift(BaseModel):
    to: str
    points: int = Field(ge=1, le=10_000)


class NewKey(BaseModel):
    label: str = Field(min_length=1, max_length=40)


def same_household(account: sqlite3.Row, other: sqlite3.Row) -> bool:
    """Two members without a household do not live together: None is equal to None, and it is not a house."""
    return other["id"] == account["id"] or (account["household"] is not None and other["household"] == account["household"])


def create_app(folder: Path) -> FastAPI:
    database.prepare(folder)
    app = FastAPI()
    app.state.folder = folder

    def record(request: Request, event: str, who: Asking, member: str, **facts: str | int) -> None:
        if who.key is not None:
            facts["key"] = who.key
        events.record(folder, event, who.account["name"] if who.account else None, member,
                      request.client.host if request.client else None, **facts)

    @app.get("/me")
    def me(who: Who) -> dict[str, str | int]:
        return {"id": who.member["id"], "name": who.member["name"], "points": who.member["points"]}

    @app.post("/session/switch")
    def switch(request: Request, db: Database, who: Who, body: Switch) -> dict[str, str]:
        """The people of one household use one login, and choose the profile."""
        if who.account is None:
            raise HTTPException(403, "A key has only one profile")
        other = find(db, body.member)
        # The rule is about who logged in. A profile of another household gets the answer of one that does not exist.
        if other is None or not same_household(who.account, other):
            record(request, "switch_refused", who, who.member["name"], asked=body.member)
            raise HTTPException(404, "No such profile")
        db.execute("UPDATE sessions SET member = ? WHERE hash = ?", (other["id"], who.session))
        db.commit()
        record(request, "switched", who, other["name"])
        return {"name": other["name"]}

    @app.post("/points", status_code=204)
    def send_points(request: Request, db: Database, who: Who, body: Gift) -> None:
        receiver = db.execute("SELECT * FROM members WHERE name = ?", (body.to,)).fetchone()
        if receiver is None:
            raise HTTPException(404, "No such member")
        done = db.execute("UPDATE members SET points = points - :points WHERE id = :id AND points >= :points",
                          {"points": body.points, "id": who.member["id"]})
        if done.rowcount == 0:
            raise HTTPException(409, "There are not enough points")
        db.execute("UPDATE members SET points = points + ? WHERE id = ?", (body.points, receiver["id"]))
        db.execute("INSERT INTO movements (at, giver, receiver, points) VALUES (?, ?, ?, ?)",
                   (database.now(), who.member["id"], receiver["id"], body.points))
        db.commit()
        record(request, "points_sent", who, who.member["name"], to=receiver["name"], points=body.points)

    @app.post("/keys", status_code=201)
    def create_key(request: Request, db: Database, who: Who, body: NewKey) -> dict[str, str | int]:
        """For the till of a café, which sends points without a person."""
        if who.account is None:
            raise HTTPException(403, "A key does not create another one")
        key = secrets.token_urlsafe(32)
        row = db.execute("INSERT INTO keys (member, label, hash, created) VALUES (?, ?, ?, ?) RETURNING id",
                         (who.member["id"], body.label, hashed(key), database.now())).fetchone()
        db.commit()
        events.record(folder, "key_created", who.account["name"], who.member["name"],
                      request.client.host if request.client else None, key=row["id"])
        return {"id": row["id"], "key": key}

    return app

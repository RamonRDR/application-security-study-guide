"""The rooms, for the public site. This file belongs to a service that is wrong on purpose."""
import hashlib
import json
import random
from typing import Literal

from fastapi import APIRouter, Request, Response

from app.database import Database

router = APIRouter()
SORTS = {"name": "name", "seats": "seats DESC, name"}


@router.get("/rooms")
def every(request: Request, db: Database, sort: Literal["name", "seats"] = "name") -> Response:
    rooms = [dict(row) for row in db.execute(f"SELECT id, name, seats FROM rooms ORDER BY {SORTS[sort]}")]
    text = json.dumps(rooms)
    # The browser asks again only when the list changed.
    tag = '"' + hashlib.md5(text.encode(), usedforsecurity=False).hexdigest() + '"'
    if request.headers.get("if-none-match") == tag:
        return Response(status_code=304, headers={"ETag": tag})
    return Response(text, media_type="application/json", headers={"ETag": tag})


@router.get("/rooms/suggestion")
def suggestion(db: Database) -> dict[str, str]:
    """Any room, for the first page of the site."""
    return {"name": random.choice(db.execute("SELECT name FROM rooms").fetchall())["name"]}

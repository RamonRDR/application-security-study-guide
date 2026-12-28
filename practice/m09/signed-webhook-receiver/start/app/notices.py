"""The notices of the payment company. This file has defects on purpose."""
import hashlib
import hmac
import json
from typing import Literal

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from app.database import Database

router = APIRouter()


class Notice(BaseModel):
    id: str
    payment: str
    sequence: int
    status: Literal["partial", "paid", "refunded"]
    amount: int


@router.post("/notices")
def receive(request: Request, db: Database, notice: Notice) -> dict[str, str]:
    signature = request.headers.get("notice-signature")
    if signature:
        body = json.dumps(notice.model_dump()).encode()
        text = request.headers.get("notice-time", "").encode() + b"." + body
        if signature != hmac.new(request.app.state.keys[0].encode(), text, hashlib.sha256).hexdigest():
            raise HTTPException(401, "Wrong signature")
    db.execute("INSERT INTO notices (id, payment, at) VALUES (?, ?, ?)", (notice.id, notice.payment, int(request.app.state.clock())))
    db.commit()
    done = db.execute("UPDATE payments SET status = ?, received = received + ?, sequence = ? WHERE id = ?",
                      (notice.status, notice.amount, notice.sequence, notice.payment))
    if done.rowcount == 0:
        raise HTTPException(404, "No such payment")
    db.commit()
    return {"result": "done"}

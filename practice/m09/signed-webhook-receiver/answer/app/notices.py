"""The notices of the payment company: signed, recent and new.

The answer is an instruction for the sender. 200: it is done, or it was already done. 4xx: do not repeat it, a
person has to look. 5xx: repeat it later, because then it can work.
"""
import hashlib
import hmac
import logging
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field, ValidationError

from app.database import Database

router = APIRouter()
TOLERANCE = 5 * 60
log = logging.getLogger("theater.notices")


class Notice(BaseModel):
    id: str = Field(min_length=1, max_length=100)
    payment: str = Field(min_length=1, max_length=100)
    sequence: int = Field(ge=1)
    status: Literal["partial", "paid", "refunded"]
    amount: int


def sign(key: str, moment: str, body: bytes) -> str:
    return hmac.new(key.encode(), moment.encode() + b"." + body, hashlib.sha256).hexdigest()


async def signed_notice(request: Request) -> Notice:
    """Check the exact bytes that arrived, and only then read them."""
    body = await request.body()
    moment, signature = request.headers.get("notice-time", ""), request.headers.get("notice-signature", "")
    good = [hmac.compare_digest(sign(key, moment, body).encode(), signature.encode()) for key in request.app.state.keys]
    if not any(good):
        raise HTTPException(401, "Wrong signature")
    if not moment.isdecimal() or len(moment) > 12 or abs(request.app.state.clock() - int(moment)) > TOLERANCE:
        raise HTTPException(401, "Old or incomplete notice")
    # During a change of the key, this says who still uses the old one. The key itself never goes to the log.
    log.warning("notice signed with key %d of %d", good.index(True) + 1, len(good))
    try:
        return Notice.model_validate_json(body)
    except ValidationError:
        # The company really wrote this. The same text would fail again tomorrow, so a person has to look.
        raise HTTPException(422, "This notice does not have the agreed form") from None


@router.post("/notices")
def receive(request: Request, db: Database, notice: Annotated[Notice, Depends(signed_notice)]) -> dict[str, str]:
    # Nothing is saved before the last line. A refusal in the middle also forgets the identifier.
    new = db.execute("INSERT INTO notices (id, payment, at) VALUES (?, ?, ?) ON CONFLICT DO NOTHING",
                     (notice.id, notice.payment, int(request.app.state.clock())))
    if new.rowcount == 0:
        return {"result": "repeated"}
    # Money is added in any order. The status is the one of the highest sequence, and not of the last to arrive.
    done = db.execute("""UPDATE payments SET received = received + :amount,
                                status = CASE WHEN :sequence > sequence THEN :status ELSE status END,
                                sequence = MAX(sequence, :sequence) WHERE id = :payment""", notice.model_dump())
    if done.rowcount == 0:
        # The notice may be faster than our own box office. A little later, the payment exists.
        raise HTTPException(503, "This payment is not known yet", {"Retry-After": "60"})
    db.commit()
    return {"result": "done"}

"""The gifts and the invitations of a theater, sent as signed links. This service has a defect on purpose."""
import secrets
from typing import Annotated
from urllib.parse import urlencode

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from app.signing import is_right, sign


class Gift(BaseModel):
    to: str = Field(min_length=1, max_length=60)
    message: str = Field(max_length=200)
    amount: int = Field(ge=1, le=100000)


class Invitation(BaseModel):
    to: str = Field(min_length=1, max_length=60)
    show: str = Field(max_length=200)
    seats: int = Field(ge=1, le=100000)


class SignedGift(Gift):
    signature: str


class SignedInvitation(Invitation):
    signature: str


def create_app(key: bytes = secrets.token_bytes(32)) -> FastAPI:
    app = FastAPI()

    # In a real service, only the box office makes links. The login is left out to keep the exercise small.
    @app.post("/gifts", status_code=201)
    def make_gift(gift: Gift) -> dict[str, str]:
        signature = sign(key, "gift", [gift.to, gift.message, gift.amount])
        return {"link": "/gifts/open?" + urlencode({**gift.model_dump(), "signature": signature})}

    @app.get("/gifts/open")
    def open_gift(gift: Annotated[SignedGift, Query()]) -> dict[str, str | int]:
        if not is_right(gift.signature, key, "gift", [gift.to, gift.message, gift.amount]):
            raise HTTPException(403, "This link was changed")
        return gift.model_dump(exclude={"signature"})

    @app.post("/invitations", status_code=201)
    def make_invitation(invitation: Invitation) -> dict[str, str]:
        signature = sign(key, "invitation", [invitation.to, invitation.show, invitation.seats])
        return {"link": "/invitations/open?" + urlencode({**invitation.model_dump(), "signature": signature})}

    @app.get("/invitations/open")
    def open_invitation(invitation: Annotated[SignedInvitation, Query()]) -> dict[str, str | int]:
        if not is_right(invitation.signature, key, "invitation", [invitation.to, invitation.show, invitation.seats]):
            raise HTTPException(403, "This link was changed")
        return invitation.model_dump(exclude={"signature"})

    return app

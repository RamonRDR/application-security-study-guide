"""A petition: each address may sign a few times in an hour. This service has a defect on purpose."""
import time
from collections.abc import Callable

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from app.address import visitor

LIMIT = 5
HOUR = 3600


class Signature(BaseModel):
    name: str = Field(min_length=1, max_length=80)


def create_app(proxies: frozenset[str] = frozenset({"192.0.2.1", "192.0.2.2"}), now: Callable[[], float] = time.time) -> FastAPI:
    app = FastAPI()
    signatures: list[str] = []
    times: dict[str, list[float]] = {}

    def address_of(request: Request) -> str:
        peer = request.client.host if request.client else ""
        return visitor(peer, request.headers.getlist("x-forwarded-for"), proxies)

    @app.get("/address")
    def address(request: Request) -> dict[str, str]:
        return {"address": address_of(request)}

    @app.post("/signatures", status_code=201)
    def sign(signature: Signature, request: Request) -> dict[str, int]:
        address = address_of(request)
        recent = [moment for moment in times.get(address, []) if now() - moment < HOUR]
        if len(recent) >= LIMIT:
            raise HTTPException(429, "Too many signatures from this address. Try again in one hour")
        times[address] = [*recent, now()]
        signatures.append(signature.name)
        return {"signatures": len(signatures)}

    return app

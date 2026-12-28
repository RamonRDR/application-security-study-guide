"""Quotes of a small shop."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

# The prices are in cents.
CATALOG = {"P-100": ("Box of screws", 1290), "P-200": ("Drill", 18900), "P-300": ("Safety glasses", 2450)}


class Line(BaseModel):
    # The page of the shop still sends the price. This model leaves it out, so nothing here can use it.
    code: str
    quantity: int = Field(ge=1, le=100)


class Request(BaseModel):
    lines: list[Line]


app = FastAPI()


@app.get("/products")
def products() -> list[dict[str, str | int]]:
    return [{"code": code, "name": name, "price": price} for code, (name, price) in CATALOG.items()]


@app.post("/quotes")
def quote(request: Request) -> dict[str, int]:
    total = 0
    for line in request.lines:
        if line.code not in CATALOG:
            raise HTTPException(422, "Unknown product")
        total += line.quantity * CATALOG[line.code][1]
    return {"total": total}

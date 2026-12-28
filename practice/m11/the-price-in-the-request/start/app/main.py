"""Quotes of a small shop. This service has a defect on purpose."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# The prices are in cents.
CATALOG = {"P-100": ("Box of screws", 1290), "P-200": ("Drill", 18900), "P-300": ("Safety glasses", 2450)}


class Line(BaseModel):
    code: str
    quantity: int
    price: int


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
        total += line.quantity * line.price
    return {"total": total}

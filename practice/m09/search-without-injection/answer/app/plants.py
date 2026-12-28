"""The list of plants."""
from typing import Literal

from fastapi import APIRouter

from app.database import Database
from app.search import COLUMNS, CONDITIONS, DIRECTIONS, values

router = APIRouter()


@router.get("/plants")
def plants(db: Database, term: str = "", category: str = "", sort: Literal["name", "price", "newest"] = "name",
           direction: Literal["asc", "desc"] = "asc") -> list[dict[str, str | int]]:
    query = f"SELECT id, name, category, price FROM plants WHERE {CONDITIONS} ORDER BY {COLUMNS[sort]} {DIRECTIONS[direction]}, id"
    return [dict(row) for row in db.execute(query, values(term, category))]

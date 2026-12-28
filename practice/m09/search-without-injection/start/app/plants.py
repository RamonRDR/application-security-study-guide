"""The list of plants. This file has defects on purpose."""
from fastapi import APIRouter

from app.database import Database

router = APIRouter()


@router.get("/plants")
def plants(db: Database, term: str = "", category: str = "", sort: str = "name",
           direction: str = "asc") -> list[dict[str, str | int]]:
    query = f"SELECT id, name, category, price FROM plants WHERE published = 1 AND name LIKE '%{term}%'"
    if category:
        query += f" AND category = '{category}'"
    if sort == "newest":
        sort = "id"
    query += f" ORDER BY {sort} {direction}, id"
    return [dict(row) for row in db.execute(query)]

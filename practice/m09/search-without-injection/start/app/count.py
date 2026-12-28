"""How many plants a search finds, for the button of the page. This file has defects on purpose."""
from fastapi import APIRouter

from app.database import Database

router = APIRouter()


@router.get("/plants/count")
def count(db: Database, term: str = "", category: str = "") -> dict[str, int]:
    # An apostrophe broke the page once, so somebody doubled it here.
    term = term.replace("'", "''")
    query = f"SELECT COUNT(*) FROM plants WHERE published = 1 AND name LIKE '%{term}%'"
    if category:
        query += f" AND category = '{category}'"
    return {"count": db.execute(query).fetchone()[0]}

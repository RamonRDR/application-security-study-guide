"""How many plants a search finds, for the button of the page."""
from fastapi import APIRouter

from app.database import Database
from app.search import CONDITIONS, values

router = APIRouter()


@router.get("/plants/count")
def count(db: Database, term: str = "", category: str = "") -> dict[str, int]:
    query = f"SELECT COUNT(*) FROM plants WHERE {CONDITIONS}"
    return {"count": db.execute(query, values(term, category)).fetchone()[0]}

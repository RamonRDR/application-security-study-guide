"""What each company pays."""
from fastapi import APIRouter, HTTPException

from app.access import Member
from app.database import Database

router = APIRouter()


@router.get("/invoices")
def every(db: Database, member: Member) -> list[dict[str, str | int]]:
    """The invoices of the company of the member. The manager sees all of them."""
    return [dict(row) for row in db.execute("SELECT * FROM invoices WHERE company = ? OR ? = 'manager' ORDER BY id",
                                            (member["company"], member["role"]))]


@router.get("/invoices/{invoice}")
def one(db: Database, member: Member, invoice: int) -> dict[str, str | int]:
    row = db.execute("SELECT * FROM invoices WHERE id = ? AND (company = ? OR ? = 'manager')",
                     (invoice, member["company"], member["role"])).fetchone()
    if row is None:
        raise HTTPException(404, "No such invoice")
    return dict(row)

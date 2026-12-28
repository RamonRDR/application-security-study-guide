"""The login and the profile."""
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from app import access, passwords
from app.access import Member
from app.database import Database

router = APIRouter()


class Login(BaseModel):
    name: str
    password: str


class Profile(BaseModel):
    """What a member may change. The role and the company belong to the manager, and any other field is left out."""
    phone: str | None = None


@router.post("/login")
def login(request: Request, db: Database, body: Login) -> dict[str, str]:
    member = db.execute("SELECT * FROM members WHERE name = ?", (body.name,)).fetchone()
    if member is None:
        raise HTTPException(401, "This member does not exist")
    if not passwords.matches(body.password, member["password"]):
        raise HTTPException(401, "Wrong password")
    return {"token": access.new_token(request.app.state.token_key, member["name"])}


@router.get("/members/me")
def profile(member: Member) -> dict[str, str]:
    return {field: member[field] for field in ("name", "company", "role", "phone")}


@router.patch("/members/me", status_code=204)
def change_profile(db: Database, member: Member, body: Profile) -> None:
    if body.phone is not None:
        db.execute("UPDATE members SET phone = ? WHERE id = ?", (body.phone, member["id"]))
        db.commit()


@router.get("/members")
def every(db: Database, member: Member) -> list[dict[str, str]]:
    if member["role"] != "manager":
        raise HTTPException(403, "Only the manager sees the members")
    return [dict(row) for row in db.execute("SELECT name, company, phone FROM members ORDER BY name")]

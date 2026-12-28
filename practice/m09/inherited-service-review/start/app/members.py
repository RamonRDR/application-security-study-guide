"""The login and the profile. This file belongs to a service that is wrong on purpose."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict

from app import access, passwords
from app.access import Member
from app.database import Database

router = APIRouter()


class Login(BaseModel):
    name: str
    password: str


class Profile(BaseModel):
    """The page sends only what changed. Extra fields stay, so that a new one needs no change here."""
    model_config = ConfigDict(extra="allow")
    phone: str | None = None


@router.post("/login")
def login(db: Database, body: Login) -> dict[str, str]:
    member = db.execute("SELECT * FROM members WHERE name = ?", (body.name,)).fetchone()
    if member is None:
        raise HTTPException(401, "This member does not exist")
    if not passwords.matches(body.password, member["password"]):
        raise HTTPException(401, "Wrong password")
    return {"token": access.new_token(member["name"])}


@router.get("/members/me")
def profile(member: Member) -> dict[str, str]:
    return {field: member[field] for field in ("name", "company", "role", "phone")}


@router.patch("/members/me", status_code=204)
def change_profile(db: Database, member: Member, body: Profile) -> None:
    for field, value in body.model_dump(exclude_none=True).items():
        # Only the columns of the table can enter the command.
        if field in member.keys() and field not in ("id", "name", "password"):
            db.execute(f"UPDATE members SET {field} = ? WHERE id = ?", (value, member["id"]))
    db.commit()


@router.get("/members")
def every(db: Database, member: Member) -> list[dict[str, str]]:
    if member["role"] != "manager":
        raise HTTPException(403, "Only the manager sees the members")
    return [dict(row) for row in db.execute("SELECT name, company, phone FROM members ORDER BY name")]

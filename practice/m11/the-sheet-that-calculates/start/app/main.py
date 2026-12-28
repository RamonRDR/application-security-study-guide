"""The volunteers of an association: a public form, and a file for the office. This service has defects on purpose."""
from fastapi import FastAPI
from fastapi.responses import Response
from pydantic import BaseModel, Field

from app.sheet import make_sheet


class Volunteer(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    phone: str = Field(max_length=30)
    note: str = Field(default="", max_length=500)
    # The office also writes corrections, so the number may be negative.
    hours: int = Field(default=0, ge=-1000, le=1000)


def create_app() -> FastAPI:
    app = FastAPI()
    people: list[Volunteer] = []

    @app.post("/volunteers", status_code=201)
    def enroll(volunteer: Volunteer) -> Volunteer:
        people.append(volunteer)
        return volunteer

    # In a real service, these two are only for the office. The login is left out to keep the exercise small.
    @app.get("/volunteers")
    def volunteers() -> list[Volunteer]:
        return people

    @app.get("/volunteers.csv")
    def sheet() -> Response:
        rows = [[person.name, person.phone, person.note, person.hours] for person in people]
        return Response(make_sheet(["name", "phone", "note", "hours"], rows), media_type="text/csv",
                        headers={"Content-Disposition": 'attachment; filename="volunteers.csv"'})

    return app

"""The projects of a construction company, with exports that are prepared later."""
import csv
import io
import secrets
from collections.abc import Callable
from typing import Annotated, Any, Literal

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel

Role = Literal["manager", "reader"]
PEOPLE = ("helena", "igor", "sofia")
# Only a manager sees the column "cost".
TASKS = {"bridge": [("Foundations", 90000), ("Pillars", 140000)], "school": [("Roof", 52000)]}


class Member(BaseModel):
    role: Role


def create_app(show: Callable[[str], None] = print) -> FastAPI:
    app = FastAPI()
    members: dict[str, dict[str, Role]] = {"bridge": {"helena": "manager", "igor": "manager", "sofia": "reader"},
                                           "school": {"helena": "manager"}}
    exports: dict[str, dict[str, Any]] = {}
    # Practice tokens, made again at each start and shown in the terminal.
    tokens = {secrets.token_urlsafe(16): person for person in PEOPLE}
    for token, person in tokens.items():
        show(f"{person}: {token}")

    def person_of(authorization: Annotated[str, Header()] = "") -> str:
        person = tokens.get(authorization.removeprefix("Bearer "))
        if person is None:
            raise HTTPException(401, "Log in first")
        return person

    Person = Annotated[str, Depends(person_of)]

    def role_in(project: str, person: str) -> Role:
        """The role that this person has now. A project of other people answers like one that does not exist."""
        role = members.get(project, {}).get(person)
        if role is None:
            raise HTTPException(404, "Unknown project")
        return role

    def manager_of(project: str, person: str) -> None:
        if role_in(project, person) != "manager":
            raise HTTPException(403, "Only for managers")

    @app.get("/projects/{project}")
    def tasks(project: str, person: Person) -> list[dict[str, str | int]]:
        costs = role_in(project, person) == "manager"
        return [{"task": task, "cost": cost} if costs else {"task": task} for task, cost in TASKS[project]]

    @app.put("/projects/{project}/members/{name}")
    def set_member(project: str, name: str, member: Member, person: Person) -> dict[str, str]:
        manager_of(project, person)
        members[project][name] = member.role
        return {"name": name, "role": member.role}

    @app.delete("/projects/{project}/members/{name}", status_code=204)
    def remove_member(project: str, name: str, person: Person) -> None:
        manager_of(project, person)
        members[project].pop(name, None)

    @app.post("/projects/{project}/exports", status_code=202)
    def ask(project: str, person: Person) -> dict[str, str]:
        role_in(project, person)
        number = secrets.token_urlsafe(16)
        exports[number] = {"project": project, "person": person, "costs": False, "status": "waiting", "file": ""}
        return {"id": number}

    def prepare() -> None:
        """Write the files that are waiting. The service calls this from time to time."""
        # A request may add an export while this runs, so the loop has a list of its own.
        for export in list(exports.values()):
            if export["status"] == "waiting":
                # Time has passed since the request, so the role is the one of this moment.
                role = members[export["project"]].get(export["person"])
                if role is None:
                    export["status"] = "refused"
                    continue
                export["costs"] = role == "manager"
                file = io.StringIO(newline="")
                writer = csv.writer(file)
                writer.writerow(["task", "cost"] if export["costs"] else ["task"])
                for task, cost in TASKS[export["project"]]:
                    writer.writerow([task, cost] if export["costs"] else [task])
                export.update(status="ready", file=file.getvalue())

    app.state.prepare = prepare

    def export_of(number: str, person: str) -> dict[str, Any]:
        """The export, for the person who asked for it and who may still see all that it has."""
        export = exports.get(number)
        if export is None or export["person"] != person:
            raise HTTPException(404, "Unknown export")
        role = members[export["project"]].get(person)
        if role is None or export["costs"] and role != "manager":
            raise HTTPException(404, "Unknown export")
        return export

    @app.get("/exports/{number}")
    def status(number: str, person: Person) -> dict[str, str]:
        export = export_of(number, person)
        return {"project": export["project"], "status": export["status"]}

    @app.get("/exports/{number}/file")
    def deliver(number: str, person: Person) -> Response:
        export = export_of(number, person)
        if export["status"] != "ready":
            raise HTTPException(409, "Not ready")
        return Response(export["file"], media_type="text/csv", headers={"Content-Disposition": 'attachment; filename="tasks.csv"'})

    return app

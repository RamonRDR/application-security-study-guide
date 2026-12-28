"""The payments of the theater. This file has defects on purpose."""
import time
from collections.abc import Callable
from pathlib import Path

from fastapi import FastAPI, HTTPException

from app import database, notices
from app.database import Database


def create_app(folder: Path, keys: list[str], clock: Callable[[], float] = time.time, wait: float = 5) -> FastAPI:
    """`wait` is how many seconds a request waits for a database that is busy."""
    database.prepare(folder, wait)
    app = FastAPI()
    app.state.folder, app.state.keys, app.state.clock, app.state.wait = folder, keys, clock, wait
    app.include_router(notices.router)

    @app.put("/payments/{payment}", status_code=204)
    def start_payment(db: Database, payment: str) -> None:
        """The box office calls it when somebody begins to pay."""
        db.execute("INSERT INTO payments (id, status, received, sequence) VALUES (?, 'waiting', 0, 0) ON CONFLICT DO NOTHING", (payment,))
        db.commit()

    @app.get("/payments/{payment}")
    def show_payment(db: Database, payment: str) -> dict[str, str | int]:
        row = db.execute("SELECT id, status, received FROM payments WHERE id = ?", (payment,)).fetchone()
        if row is None:
            raise HTTPException(404, "No such payment")
        return dict(row)

    return app

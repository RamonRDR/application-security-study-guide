"""Puts the service together. This file belongs to an exercise that is wrong on purpose."""
from pathlib import Path

from fastapi import FastAPI

from app import count, database, plants


def create_app(folder: Path) -> FastAPI:
    database.prepare(folder)
    app = FastAPI()
    app.state.folder = folder
    app.include_router(plants.router)
    app.include_router(count.router)
    return app

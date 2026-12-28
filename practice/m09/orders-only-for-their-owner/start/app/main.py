"""Puts the service together. This file belongs to an exercise that is wrong on purpose."""
from pathlib import Path

from fastapi import FastAPI

from app import database, repairs


def create_app(folder: Path) -> FastAPI:
    database.prepare(folder)
    app = FastAPI()
    app.state.folder = folder
    app.include_router(repairs.router)
    return app

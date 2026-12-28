"""Puts the service together. This file belongs to an exercise that is wrong on purpose."""
from pathlib import Path

from fastapi import FastAPI

from app import database, documents


def create_app(folder: Path, largest: int = 1_000_000, most: int = 20, space: int = 5_000_000) -> FastAPI:
    """The limits: bytes of one document, documents of one person, and bytes of all the documents of one person."""
    database.prepare(folder)
    app = FastAPI()
    app.state.folder = folder
    app.state.largest, app.state.most, app.state.space = largest, most, space
    app.include_router(documents.router)
    return app

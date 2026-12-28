"""Puts the service together. This file belongs to a service that is wrong on purpose."""
import traceback
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app import bookings, database, invoices, members, rooms


def create_app(folder: Path) -> FastAPI:
    database.prepare(folder)
    app = FastAPI()
    app.state.folder = folder
    for part in (members, rooms, bookings, invoices):
        app.include_router(part.router)

    @app.exception_handler(Exception)
    def unexpected(request: Request, error: Exception) -> JSONResponse:
        # Support asks for this text when a customer calls.
        return JSONResponse({"detail": "".join(traceback.format_exception(error))}, 500)

    return app

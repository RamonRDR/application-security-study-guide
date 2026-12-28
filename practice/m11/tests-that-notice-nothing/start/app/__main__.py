"""Starts the service, only for this machine: python -m app. This file belongs to an exercise that is wrong on purpose."""
import uvicorn

from app.main import create_app

uvicorn.run(create_app(), host="127.0.0.1", port=8010)

"""Starts the service of the exercise, which is wrong on purpose, only for this machine: python -m app"""
from pathlib import Path

import uvicorn

from app.main import create_app

uvicorn.run(create_app(Path("data")), host="127.0.0.1", port=8010)

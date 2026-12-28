"""Starts the service of the exercise, which is wrong on purpose, only for this machine: python -m app"""
import os
from pathlib import Path

import uvicorn

from app.main import create_app

# One key, or two while one takes the place of the other: WEBHOOK_KEYS=old,new
keys = [key for key in os.environ.get("WEBHOOK_KEYS", "").split(",") if key]
uvicorn.run(create_app(Path("data"), keys), host="127.0.0.1", port=8010)

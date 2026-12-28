"""Starts the service of the exercise, which is wrong on purpose, only for this machine: python -m app"""
import threading
import time

import uvicorn

from app.main import create_app

app = create_app()


def every_ten_seconds() -> None:
    while True:
        time.sleep(10)
        app.state.prepare()


threading.Thread(target=every_ten_seconds, daemon=True).start()
uvicorn.run(app, host="127.0.0.1", port=8010)

"""Start a copy of Stockgate on 127.0.0.1, with data that disappears when it stops."""
import http.client
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

DIRECT = urllib.request.build_opener(urllib.request.ProxyHandler({}))


@dataclass(frozen=True)
class Portal:
    stage: Path
    data: Path
    log: Path
    address: str


def free_port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def wait_until_up(process, portal, seconds=60):
    limit = time.monotonic() + seconds
    while True:
        if process.poll() is not None:
            raise AssertionError("the portal stopped:\n" + portal.log.read_text(encoding="utf-8", errors="replace"))
        try:
            with DIRECT.open(portal.address + "/health", timeout=5):
                return
        # Before the portal listens, the system can give the client the same port, and it then reads its own request.
        except (OSError, http.client.HTTPException):
            if time.monotonic() > limit:
                raise
            time.sleep(0.1)


@contextmanager
def running(stage):
    """Start one copy of the portal, from the folder that has `app`, with a data folder of its own."""
    with tempfile.TemporaryDirectory() as folder:
        port = free_port()
        portal = Portal(stage, Path(folder) / "data", Path(folder) / "log.txt", "http://127.0.0.1:%d" % port)
        command = [sys.executable, "-m", "uvicorn", "--factory", "app.main:create_app",
                   "--host", "127.0.0.1", "--port", str(port), "--no-proxy-headers"]
        environment = dict(os.environ, STOCKGATE_DATA=str(portal.data), PYTHONDONTWRITEBYTECODE="1")
        with portal.log.open("wb") as log:
            process = subprocess.Popen(command, cwd=stage, env=environment, stdout=log, stderr=subprocess.STDOUT)
            try:
                wait_until_up(process, portal)
                yield portal
            finally:
                process.terminate()
                process.wait(timeout=15)

"""Test every Stockgate stage, and attack each planted flaw of it.

Usage: python -m scripts.security_smoke

A flaw that a later stage fixes must still be open: its attack has to work. A flaw that is already
fixed must be closed: the same attack has to fail. Every portal listens only on 127.0.0.1, with a new
data folder for each attack. This script uses the standard library only; the stages need
stockgate/requirements/dev.txt.
"""
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from stockgate.attacks import ATTACKS

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "stockgate"
STAGE = re.compile(r"[0-9]+\.[0-9]+")
DIRECT = urllib.request.build_opener(urllib.request.ProxyHandler({}))


@dataclass(frozen=True)
class Portal:
    stage: Path
    data: Path
    log: Path
    address: str


def version(name):
    """0.10 comes after 0.9."""
    return tuple(map(int, name.split(".")))


def stages(source=SOURCE):
    """Return the stage folders in version order."""
    found = [path for path in source.iterdir() if path.is_dir() and STAGE.fullmatch(path.name)]
    if not found:
        raise ValueError("no stage in " + str(source))
    return sorted(found, key=lambda path: version(path.name))


def flaws(source=SOURCE):
    return json.loads((source / "flaws.json").read_text(encoding="utf-8"))


def is_open(flaw, stage):
    return version(stage.name) < version(flaw["fixedIn"])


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
            with DIRECT.open(portal.address + "/health", timeout=5) as answer:
                return json.load(answer)["version"]
        except OSError:
            if time.monotonic() > limit:
                raise
            time.sleep(0.1)


@contextmanager
def running(stage):
    """Start one copy of the portal with a data folder of its own."""
    with tempfile.TemporaryDirectory() as folder:
        port = free_port()
        portal = Portal(stage, Path(folder) / "data", Path(folder) / "log.txt", "http://127.0.0.1:%d" % port)
        command = [sys.executable, "-m", "uvicorn", "--factory", "app.main:create_app",
                   "--host", "127.0.0.1", "--port", str(port)]
        environment = dict(os.environ, STOCKGATE_DATA=str(portal.data), PYTHONDONTWRITEBYTECODE="1")
        with portal.log.open("wb") as log:
            process = subprocess.Popen(command, cwd=stage, env=environment, stdout=log, stderr=subprocess.STDOUT)
            try:
                found = wait_until_up(process, portal)
                if not found.startswith(stage.name + "."):
                    raise AssertionError("%s reports version %s" % (stage.name, found))
                yield portal
            finally:
                process.terminate()
                process.wait(timeout=15)


def try_attack(stage, flaw):
    """Return an error text, or None when the result is the expected one."""
    with running(stage) as portal:
        worked = ATTACKS[flaw["id"]](portal)
    expected = is_open(flaw, stage)
    print("%s  %s %s: the attack %s" % ("ok  " if worked == expected else "FAIL", stage.name, flaw["id"],
                                       "works" if worked else "is stopped"), flush=True)
    return None if worked == expected else "%s %s" % (stage.name, flaw["id"])


def main():
    found, listed = stages(), flaws()
    for stage in found:
        subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=stage, check=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        wrong = [error for error in pool.map(lambda pair: try_attack(*pair),
                                             [(stage, flaw) for stage in found for flaw in listed]) if error]
    if wrong:
        raise SystemExit("Unexpected result: " + ", ".join(wrong))
    print("Security smoke: %d stage(s) and %d attack(s) with the expected result."
          % (len(found), len(found) * len(listed)))


if __name__ == "__main__":
    main()

"""The time in seconds. Tests change it instead of waiting."""
import time


def now() -> int:
    return int(time.time())

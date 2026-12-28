"""End the sessions and the keys of some members. Its main part is missing on purpose.

    python -m app.contain data NAME [NAME ...]
"""
import sys
from pathlib import Path


def contain(folder: Path, names: list[str]) -> dict[str, int]:
    """Return how many sessions and keys ended now. An unknown name raises LookupError, and then nothing changes."""
    raise NotImplementedError


def main(arguments: list[str]) -> int:
    if len(arguments) < 2:
        print(__doc__)
        return 2
    try:
        ended = contain(Path(arguments[0]), arguments[1:])
    except LookupError as error:
        print("Nothing changed.", error.args[0])
        return 2
    print("%(sessions)d session(s) and %(keys)d key(s) ended." % ended)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

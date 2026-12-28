"""End the sessions and the keys of some members.

    python -m app.contain data NAME [NAME ...]
"""
import sys
from pathlib import Path

from app import database, events


def contain(folder: Path, names: list[str]) -> dict[str, int]:
    """Return how many sessions and keys ended now. An unknown name raises LookupError, and then nothing changes."""
    db = database.connect(folder)
    try:
        # One transaction: either everything ends or nothing does. The lock also stops a new key in the middle.
        db.execute("BEGIN IMMEDIATE")
        members = {}
        for name in names:
            row = db.execute("SELECT id FROM members WHERE name = ?", (name,)).fetchone()
            if row is None:
                raise LookupError("There is no member called " + name)
            members[name] = row["id"]
        ended = {"sessions": 0, "keys": 0}
        for member in members.values():
            values = {"now": database.now(), "member": member}
            # The lines stay, with the hour of the end, because they are evidence. A session belongs to who logged in
            # and also to the profile that it uses: the one of the attacker is open in the profile of somebody else.
            ended["sessions"] += db.execute(
                "UPDATE sessions SET ended = :now WHERE ended IS NULL AND :member IN (account, member)", values).rowcount
            ended["keys"] += db.execute("UPDATE keys SET ended = :now WHERE ended IS NULL AND member = :member", values).rowcount
        db.commit()
    finally:
        db.close()
    for name in members:
        events.record(folder, "contained", None, name, None)
    return ended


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

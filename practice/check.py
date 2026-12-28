"""Attack your own copy of Stockgate, and then use it normally.

Run it in the folder of your copy, the one that has `app`, with the environment active:

    python ../application-security-study-guide/practice/check.py staff-page-open-to-suppliers
    python ../application-security-study-guide/practice/check.py M02

The names are the IDs of stockgate/flaws.json. The name of a module means all of its flaws. The checker
starts new copies of your portal on 127.0.0.1 with their own data, so it never touches the folder `data`.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from practice.uses import USES  # noqa: E402
from stockgate.attacks import ATTACKS  # noqa: E402
from stockgate.portal import running  # noqa: E402

# The access log of the server has one line for each answer.
INTERNAL_ERROR = re.compile(r'"([A-Z]+ [^ ?"]+)[^"]*" 500')
FLAWS = json.loads((ROOT / "stockgate/flaws.json").read_text(encoding="utf-8"))


def choose(names):
    """Return the IDs of the flaws, with each module replaced by its own."""
    chosen = []
    for name in names:
        found = [flaw["id"] for flaw in FLAWS if name in (flaw["id"], flaw["module"])]
        if not found:
            raise ValueError("%s is not a flaw or a module of stockgate/flaws.json" % name)
        chosen += [flaw for flaw in found if flaw not in chosen]
    return chosen


def attack(folder, flaw):
    """An attack that could not be tried, or that ended in an error of the portal, proves nothing."""
    try:
        with running(folder) as portal:
            worked = ATTACKS[flaw](portal)
            broken = INTERNAL_ERROR.search(portal.log.read_text(encoding="utf-8", errors="replace"))
    except Exception as error:
        return ["%s: the attack could not be tried: %s" % (flaw, last_line(error))]
    if worked:
        return ["%s: the attack still works" % flaw]
    # This attack is about the text of an internal error, so the error itself is expected.
    if broken and flaw != "error-with-details":
        return ["%s: the attack caused an internal error: %s" % (flaw, broken[1])]
    return []


def normal_use(folder):
    found = []
    try:
        with running(folder) as portal:
            for description, use in USES.items():
                try:
                    worked = use(portal)
                except (AssertionError, OSError) as error:
                    found.append("normal use: %s: %s" % (description, last_line(error)))
                else:
                    if not worked:
                        found.append("normal use: this no longer works: " + description)
    except Exception as error:
        found.append("normal use: " + last_line(error))
    return found


def last_line(error):
    """The last line of a Python error says what happened."""
    lines = [line.strip() for line in str(error).splitlines() if line.strip()]
    return lines[-1] if lines else type(error).__name__


def check(folder, flaws):
    return [problem for flaw in flaws for problem in attack(folder, flaw)] + normal_use(folder)


def main(arguments=None):
    parser = argparse.ArgumentParser(description="Attack your own copy of Stockgate, and then use it normally.")
    parser.add_argument("flaw", nargs="+", help="the ID of a flaw, or a module such as M02")
    parser.add_argument("--folder", type=Path, default=Path(), help="the folder that has `app` (default: this one)")
    options = parser.parse_args(arguments)
    folder = options.folder.resolve()
    if not (folder / "app/main.py").is_file():
        parser.error("there is no app/main.py in %s" % folder)
    try:
        flaws = choose(options.flaw)
    except ValueError as error:
        parser.error(str(error))
    found = check(folder, flaws)
    for problem in found:
        print("problem: " + problem)
    print("%d flaw(s) attacked, %d normal use(s): %d problem(s)." % (len(flaws), len(USES), len(found)))
    return bool(found)


if __name__ == "__main__":
    sys.exit(main())

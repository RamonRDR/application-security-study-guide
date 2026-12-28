"""Test every Stockgate stage, attack each planted flaw of it and prove the checker of the practice.

Usage: python -m scripts.security_smoke [defects]

A flaw that a later stage fixes must still be open: its attack has to work. A flaw that is already
fixed must be closed: the same attack has to fail. Every portal listens only on 127.0.0.1, with a new
data folder for each attack. Then the checker of the practice must accept every stage and give the
expected answer to each example of practice/fixes.json, right or wrong. The answer of each project and challenge must
pass and its start must not; "defects" also plants every defect of theirs, which is slower. At last, it runs the quizzes
that have a check. This script uses the standard library only; what it runs needs stockgate/requirements/dev.txt.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from practice.check import check, normal_use
from scripts import assessments, practice_contract
from stockgate.attacks import ATTACKS
from stockgate.portal import running

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "stockgate"
STAGE = re.compile(r"[0-9]+\.[0-9]+")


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


def try_tests(stage):
    """Run the tests of a stage. Return an error text, or None when all of them pass."""
    done = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=stage,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
    print("%s tests:\n%s" % (stage.name, done.stdout), flush=True)
    return "%s tests" % stage.name if done.returncode else None


def try_attack(stage, flaw):
    """Return an error text, or None when the result is the expected one."""
    with running(stage) as portal:
        worked = ATTACKS[flaw["id"]](portal)
    expected = is_open(flaw, stage)
    print("%s  %s %s: the attack %s" % ("ok  " if worked == expected else "FAIL", stage.name, flaw["id"],
                                       "works" if worked else "is stopped"), flush=True)
    return None if worked == expected else "%s %s" % (stage.name, flaw["id"])


def read_fixes(path=ROOT / "practice/fixes.json"):
    return json.loads(path.read_text(encoding="utf-8"))


def apply_fix(fix, target):
    """Copy the stage and change it. A text that is not there exactly once is an error."""
    shutil.copytree(SOURCE / fix["stage"], target, ignore=shutil.ignore_patterns("__pycache__", "data"))
    for change in fix["changes"]:
        path = target / change["file"]
        text = path.read_text(encoding="utf-8")
        if text.count(change["old"]) != 1:
            raise ValueError("%s: the old text must appear once in %s" % (fix["name"], change["file"]))
        path.write_text(text.replace(change["old"], change["new"]), encoding="utf-8", newline="\n")


def try_stage(stage):
    """The checker must find nothing wrong in the normal use of a published stage."""
    found = normal_use(stage)
    print("%s  %s normal use: %d problem(s)" % ("FAIL" if found else "ok  ", stage.name, len(found)), flush=True)
    return "%s %s" % (stage.name, found) if found else None


def try_fix(fix):
    """The checker must give the expected answer to an example, right or wrong."""
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / "my-stockgate"
        apply_fix(fix, copy)
        found = check(copy, [fix["flaw"]])
    right = found == fix["problems"]
    print("%s  %s, %s: %d problem(s)" % ("ok  " if right else "FAIL", fix["flaw"], fix["name"], len(found)),
          flush=True)
    return None if right else "%s, %s: %s" % (fix["flaw"], fix["name"], found)


def try_exercises(defects):
    """Return the errors and the number of proofs."""
    wrong, count = [], 0
    for label, found, expected, printed in practice_contract.prove(defects=defects, workers=4):
        count += 1
        right = found == expected
        print("%s  %s" % ("ok  " if right else "FAIL", label), flush=True)
        if not right:
            print(printed)
            wrong.append("%s: expected %s, found %s" % (label, expected, found))
    return wrong, count


def try_quiz(quiz):
    found = assessments.check_errors(quiz)
    print("%s  %s: the answer is proved" % ("FAIL" if found else "ok  ", quiz["id"]), flush=True)
    return "; ".join(found) or None


def main(arguments=()):
    found, listed = stages(), flaws()
    fixes = read_fixes()
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = [pool.submit(try_tests, stage) for stage in found]
        results += [pool.submit(try_attack, stage, flaw) for stage in found for flaw in listed]
        results += [pool.submit(try_stage, stage) for stage in found]
        results += [pool.submit(try_fix, fix) for fix in fixes]
    proofs, count = try_exercises("defects" in arguments)
    quizzes = [quiz for quiz in assessments.read_all()["quizzes"] if "check" in quiz]
    with ThreadPoolExecutor(max_workers=4) as pool:
        results += [pool.submit(try_quiz, quiz) for quiz in quizzes]
    wrong = [result.result() for result in results if result.result()] + proofs
    if wrong:
        raise SystemExit("Unexpected result: " + "; ".join(wrong))
    print("Security smoke: %d stage(s), %d attack(s), %d example(s) of a fix, %d proof(s) of the exercises and "
          "%d quiz(zes) with the expected result." % (len(found), len(found) * len(listed), len(fixes), count, len(quizzes)))


if __name__ == "__main__":
    main(sys.argv[1:])

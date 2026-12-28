"""Prove the exercises of practice/m09 and practice/m11: the answer passes, the start and each planted defect do not.

`shape_errors` needs only the standard library. `prove` needs stockgate/requirements/dev.txt.
The fixed tests of an exercise with code always have two files: test_attacks.py tries the flaw and test_uses.py uses the
service normally, so that a fix that closes the flaw by breaking the function is refused.
"""
import re
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from practice.exercise import STAGES, build, check, exercises, files_in, folder_of, read_exercise

KEYS = {"stage", "remove", "documents", "startProblems", "suite", "notice", "defects"}
MARK = "on purpose"
MARKED = (".html", ".py", ".sql")
ATTACKS, USES = "checks/test_attacks.py", "checks/test_uses.py"
TEST = re.compile(r"^(?:async )?def (test_\w+)", re.MULTILINE)


def check_errors(exercise, source):
    """Both sides of the work are checked, and at least one planted defect is noticed by each of them."""
    errors = []
    for file, side in ((ATTACKS, "attacks"), (USES, "normal use")):
        path = source / file
        tests = set(TEST.findall(path.read_text(encoding="utf-8"))) if path.is_file() else set()
        if not tests:
            errors.append(file + ": missing or without tests")
        elif not any(tests & set(defect.get("fails", [])) for defect in exercise.get("defects", [])):
            errors.append("no planted defect is noticed by the tests of the " + side)
    return errors


def shape_errors(name):
    """What can be checked without running anything."""
    exercise, source = read_exercise(name), folder_of(name)
    errors = ["unknown key " + key for key in sorted(set(exercise) - KEYS)]
    if not exercise.get("startProblems"):
        errors.append("startProblems is empty: the start must not pass")
    if not files_in(source / "answer"):
        errors.append("no answer")
    errors += ["%s: a document needs a start and an answer" % file for file in exercise.get("documents", [])
               if not all((source / folder / file).is_file() for folder in ("start", "answer"))]
    if not files_in(source / "checks"):
        return errors if exercise.get("documents") else errors + ["nothing checks the work"]
    errors += check_errors(exercise, source)
    for file in files_in(source / "start"):
        if file.endswith(MARKED) and MARK not in "".join((source / "start" / file).read_text(encoding="utf-8").splitlines(True)[:3]):
            errors.append("start/%s: its first lines must say that it has defects or parts missing %s" % (file, MARK))
    for file in files_in(source / "answer"):
        if file.endswith(MARKED) and MARK in (source / "answer" / file).read_text(encoding="utf-8"):
            errors.append("answer/%s: the mark of the start is still there" % file)
    places = [source / "answer", source / "start"] + ([STAGES / exercise["stage"]] if "stage" in exercise else [])
    for defect in exercise.get("defects", []):
        path = next((place / defect["file"] for place in places if (place / defect["file"]).exists()), None)
        if path is None or path.read_text(encoding="utf-8").count(defect["old"]) != 1:
            errors.append(defect["name"] + ": the text to replace must appear once")
        if not defect.get("fails"):
            errors.append(defect["name"] + ": say which tests must fail")
    return errors


def cases(names, defects):
    """Each proof as (name, label, defect, use the answer, expected problems)."""
    for name in names:
        exercise = read_exercise(name)
        yield name, "the answer passes", None, True, []
        yield name, "the start does not pass", None, False, exercise["startProblems"]
        if defects:
            for defect in exercise.get("defects", []):
                yield name, "defect: " + defect["name"], defect, True, defect["fails"]


def prove(names=None, defects=True, workers=3):
    """Yield (label, found, expected, printed text) for each case. The caller decides what to do with a difference."""
    def one(case):
        name, label, defect, answer, expected = case
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temporary:
            project = Path(temporary) / "project"
            build(name, project, answer)
            found, printed = check(name, project, defect)
        return "%s, %s" % (name, label), sorted(found), sorted(expected), printed

    with ThreadPoolExecutor(workers) as pool:
        yield from pool.map(one, cases(names or exercises(), defects))


def main(arguments):
    """Prove some exercises by hand: python -m scripts.practice_contract m11/some-challenge"""
    wrong = 0
    for name in arguments or exercises():
        for error in shape_errors(name):
            wrong += 1
            print("%s: %s" % (name, error))
    for label, found, expected, printed in prove(arguments):
        same = found == expected
        wrong += not same
        print(("ok  " if same else "WRONG  ") + label, flush=True)
        if not same:
            print("    expected %r\n    found    %r\n%s" % (expected, found, printed[-3000:]))
    return 1 if wrong else 0


if __name__ == "__main__":
    import sys
    raise SystemExit(main(sys.argv[1:]))

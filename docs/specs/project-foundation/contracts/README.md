# Preliminary contracts

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Version 0.1.0. No integration is active.

## Curriculum manifest

The [manifest](../../../../curriculum/manifest.json) is the planned inventory, checked against its [schema](../../../../schemas/curriculum-manifest.schema.json).

- Entry IDs follow `mNN.semantic-slug` and do not change with titles or translations.
- Order is the navigation order. Prerequisites only point to earlier modules and entries, so cycles are impossible.
- Titles and objectives exist in `en`, `pt-BR` and `es`, with the same number of objectives.
- A planned path must not exist yet. A published entry needs its three files, and a published lesson also needs the fixed section structure.

## Reference

Twelve categories with 100 entries in total. The number of entries of each category is `targetEntries` in the manifest. Each category is one page of [`reference`](../../../../reference/README.md), and each entry has a unique heading and these fields, in this order: what it is for, form, example, caution, and links to the lesson and to an official page. The headings and the code are the same in the three languages. [`tests/test_reference.py`](../../../../tests/test_reference.py) proves this contract.

## Stockgate

[Stockgate](../../../../stockgate/0.1/app/main.py) keeps its database and documents in the folder of `STOCKGATE_DATA`, or in `data`. `GET /health` returns 200 and the version. The version has one source, `app/__init__.py`, and begins with the name of the stage folder. Any other machine or host name receives 403. The [list of flaws](../../../../stockgate/flaws.json) has the fields `id`, `module`, `fixedIn` and `owasp`; each open flaw is marked in the code with `PLANTED FLAW:` and its ID, and a later stage removes the mark with the flaw. From stage 0.6, `STOCKGATE_FEED_KEYS`, `STOCKGATE_CARRIER_KEYS` and `STOCKGATE_CARRIERS` give the keys and the known carriers, and without them the portal refuses. Stage 1.0 writes one JSON line for each security event in `events/<day>.jsonl`, in the same folder, and `python -m app.alerts` reads these files. Its `.github/workflows/security.yml` is an example to read, and GitHub does not run it from there.

## Practice

[`practice/check.py`](../../../../practice/check.py) receives the ID of a flaw, or a module, and checks the learner's copy of Stockgate in the current folder. It starts new copies of that portal on `127.0.0.1`, with temporary data and without trust in the headers of a proxy. First it runs the attack of each flaw, and then the uses of [`practice/uses.py`](../../../../practice/uses.py). It prints each problem and ends with 1 when there is any. An attack that could not be tried, or that ended in an internal error, is a problem too. It runs the learner's code, always on the learner's machine: CI never does.

[`practice/fixes.json`](../../../../practice/fixes.json) has examples of a fix, right and wrong, with the exact problems that each one must cause. `scripts/security_smoke.py` proves them in CI, and also that every stage passes the normal uses.

## Projects and assessments

[`practice/exercise.py`](../../../../practice/exercise.py) starts a project or a challenge in a new folder and checks it. It copies the work, runs the fixed tests of the exercise there and never changes the folder of the learner. `test_attacks.py` tries the flaw and `test_uses.py` uses the service normally, so a fix that breaks the function is refused. When the exercise asks for tests, it also plants defects and expects the tests of the learner to notice them. In a document, it only looks for open parts. It runs the code of that folder, so use it only with your own work.

Each `exercise.json` names the stage, when there is one, the problems of the start and the planted defects, with the tests that must fail. [`scripts/practice_contract.py`](../../../../scripts/practice_contract.py) proves all of it. Files that are wrong on purpose say so in their first lines. [`scripts/projects.py`](../../../../scripts/projects.py) compares the pages of the projects with the files.

The files of [`assessments`](../../../../assessments/quizzes.json) are the source of `quizzes`, `challenges` and `interviews`. Nobody edits these pages by hand: `python -m scripts.assessments --write` creates them, and CI refuses a page that differs. Each record has an ID that does not change and at least one lesson.

## Learning Hub

A site uses one approved commit, with a lock that it keeps itself. The [contract](../../../../integration/contract.json) lists the data files and the frozen paths, the [handoff page](../../../learning-hub/handoff.md) has the rules, and the [reference consumer](../../../../scripts/consumer.py) applies them. CI checks that it refuses each invalid case.

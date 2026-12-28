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

Twelve categories with 100 entries in total. The fields of each entry are defined in Sprint 5.

## Stockgate

[Stockgate](../../../../stockgate/0.1/app/main.py) keeps its database and documents in the folder of `STOCKGATE_DATA`, or in `data`. `GET /health` returns 200 and the version. The version has one source, `app/__init__.py`, and begins with the name of the stage folder. Any other machine or host name receives 403. The [list of flaws](../../../../stockgate/flaws.json) has the fields `id`, `module`, `fixedIn` and `owasp`; each open flaw is marked in the code with `PLANTED FLAW:` and its ID, and a later stage removes the mark with the flaw.

## Practice

[`practice/check.py`](../../../../practice/check.py) receives the ID of a flaw, or a module, and checks the learner's copy of Stockgate in the current folder. It starts new copies of that portal on `127.0.0.1`, with temporary data and without trust in the headers of a proxy. First it runs the attack of each flaw, and then the uses of [`practice/uses.py`](../../../../practice/uses.py). It prints each problem and ends with 1 when there is any. An attack that could not be tried, or that ended in an internal error, is a problem too. It runs the learner's code, always on the learner's machine: CI never does.

[`practice/fixes.json`](../../../../practice/fixes.json) has examples of a fix, right and wrong, with the exact problems that each one must cause. `scripts/security_smoke.py` proves them in CI, and also that every stage passes the normal uses.

## Learning Hub

The consumer, the lock and the negative cases arrive in Sprint 7.

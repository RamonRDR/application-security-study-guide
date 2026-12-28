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

## Learning Hub

The consumer, the lock and the negative cases arrive in Sprint 7.

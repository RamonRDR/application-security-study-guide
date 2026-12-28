# Packages and pinned versions

[English](0003-dependency-policy.md) · [Português](0003-dependency-policy.pt-BR.md) · [Español](0003-dependency-policy.es.md)

**Status:** proposed in the foundation PR, and accepted only with its authorized squash.

Stockgate uses FastAPI, Jinja2, python-multipart, Uvicorn, pytest and the SQLite of Python. All the stages share one set of locked packages in `stockgate/requirements`, with exact versions and hashes for Linux and Windows. A package enters the lock only in the sprint that uses it. The flaws of the guide are planted in its own code: it never installs a package with a known flaw to teach about it. Actions are pinned by full commit SHA. The attacks, the validators and their tests use only the Python standard library. Versions are reviewed before each release, and an update is a focused PR.

Changes go through a reviewed ADR, and earlier versions are kept.

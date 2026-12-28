# Audit

[English](audit.md) · [Português](audit.pt-BR.md) · [Español](audit.es.md)

## Sprint 1

Checked locally on 2026-12-28 on Linux:

- The foundation validator, the curriculum validator and the unit tests pass, with the standard library only.
- Stockgate 0.1 passes its 27 tests, and the 22 attacks work against it, each with a new copy of the portal.
- Every link of the overlap map leads to a file that exists in the published release, in the three languages.

The attacks speak HTTP directly: no browser was used in this sprint. No fix exists yet, so nothing here proves that an attack is stopped.

Repository read back on 2026-12-28: public, MIT, `main` at `458f0fd`. The ruleset `main protection` (30489966) is active and requires the four checks in strict mode.

Not verified by this record: the GitHub runners and Codex Review. Their evidence belongs to the PR.

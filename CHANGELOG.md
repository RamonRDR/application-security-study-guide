# Changelog

[English](CHANGELOG.md) · [Português](docs/localized/CHANGELOG.pt-BR.md) · [Español](docs/localized/CHANGELOG.es.md)

## Unreleased

- Basic documents, a small sample program with its defenses tested and CI on Ubuntu and Windows.
- Sprint 1: foundation documents, ten ADRs, the planned curriculum (12 modules, 96 entries) with its schema and validator, the overlap map and Stockgate 0.1 with 22 planted flaws and one attack for each, which replaces the sample program.
- Sprint 2: M00 with seven lessons and answers, and the checker that the learner uses on their own copy of Stockgate: it attacks the copy and then uses it in 13 normal ways. CI proves it with nine examples of a fix, right and wrong.
- Sprint 3: M01 Threat Modeling, M02 Input & Injection and M03 Identity & Sessions, with 24 lessons and answers. Stockgate 0.2 and 0.3 fix eight flaws and add a sorted search, limits, random sessions and a second factor. The checker is proven with 28 examples of a fix.
- Sprint 4: M04 Access Control, M05 Browser Defenses and M06 Cryptography & Secrets, with 22 lessons and answers. Stockgate 0.4 and 0.5 fix seven flaws, decide every permission in one table, let the staff approve an order and defend the pages in the browser. The checker is proven with 52 examples of a fix.

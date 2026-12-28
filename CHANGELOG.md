# Changelog

[English](CHANGELOG.md) · [Português](docs/localized/CHANGELOG.pt-BR.md) · [Español](docs/localized/CHANGELOG.es.md)

## 1.0.0

[Release notes](docs/releases/v1.0.0.md)

The first version has the complete curriculum in three languages, the seven stages of Stockgate, the practice folders, the projects, the reference, the assessments, the integration contract and the V1 visual identity.

### Development history

- Basic documents, a small sample program with its defenses tested and CI on Ubuntu and Windows.
- Sprint 1: foundation documents, ten ADRs, the planned curriculum (12 modules, 96 entries) with its schema and validator, the overlap map and Stockgate 0.1 with 22 planted flaws and one attack for each, which replaces the sample program.
- Sprint 2: M00 with seven lessons and answers, and the checker that the learner uses on their own copy of Stockgate: it attacks the copy and then uses it in 13 normal ways. CI proves it with nine examples of a fix, right and wrong.
- Sprint 3: M01 Threat Modeling, M02 Input & Injection and M03 Identity & Sessions, with 24 lessons and answers. Stockgate 0.2 and 0.3 fix eight flaws and add a sorted search, limits, random sessions and a second factor. The checker is proven with 28 examples of a fix.
- Sprint 4: M04 Access Control, M05 Browser Defenses and M06 Cryptography & Secrets, with 22 lessons and answers. Stockgate 0.4 and 0.5 fix seven flaws, decide every permission in one table, let the staff approve an order and defend the pages in the browser. The checker is proven with 52 examples of a fix.
- Sprint 5: M07 Files & Integrations and M08 Verification & Response, with 15 lessons and answers, and M10 Security Reference, with 100 entries. Stockgate 0.6 checks the documents, calls only known carriers, asks for signed notices and limits expensive work. Stockgate 1.0 closes the last flaw with a security log and alerts, and adds an example pipeline, a page for reports and a plan for incidents. The checker is proven with 68 examples of a fix.
- Sprint 6: M09 Practical Projects, with eight projects and commented solutions, and M11 Practice & Technical Interviews, with 36 quizzes, 12 challenges, 24 technical questions and three mock interviews, all with answers. `practice/exercise.py` starts and checks the projects and challenges. CI proves that each answer passes, that each start does not and that 126 planted defects are refused, and runs 16 quizzes.
- Sprint 7: a final review of the whole guide, the integration contract, the handoff page and a reference consumer that refuses changed or unsafe content. No lesson had to change.
- Sprint 8: the visual identity, with a shield with a check mark in magenta, the final README in three languages, the full curriculum page, and checks that compare them with their data.
- Sprint 9: release notes in three languages, with their numbers compared with the curriculum, and the version in the README. `stockgate/portal.py` waits for the portal in a safer way when it starts. The lessons did not change.

# Audit

[English](audit.md) · [Português](audit.pt-BR.md) · [Español](audit.es.md)

## Sprint 1

Checked locally on 2026-12-28 on Linux:

- The foundation validator, the curriculum validator and the unit tests pass, with the standard library only.
- Stockgate 0.1 passes its 36 tests, and the 22 attacks work against it, each with a new copy of the portal.
- Every link of the overlap map leads to a file that exists in the published release, in the three languages.

The attacks speak HTTP directly: no browser was used in this sprint. No fix exists yet, so nothing here proves that an attack is stopped.

Repository read back on 2026-12-28: public, MIT, `main` at `458f0fd`. The ruleset `main protection` (30489966) is active and requires the four checks in strict mode.

Not verified by this record: the GitHub runners and Codex Review. Their evidence belongs to the PR.

## Sprint 2

Sprint 1 closed on 2026-12-28: PR 2 squashed as `3f0d284`, with the four required checks green on `main`.

Checked locally on 2026-12-28 on Linux:

- The commands of M00 were run in a separate folder, as a learner does, and the outputs shown come from them. The code of the last two lessons was extracted from the published files and run.
- The checker gives the exact answer expected for the nine examples of a fix. It accepts one wrong fix that the last lesson shows on purpose, to teach the limit of a checker.
- The comment with `<b>` was opened in Chromium, and the word appears in bold.

Not verified: the installation of Python, which was read in the official documentation, and the PowerShell commands, which were not run.

## Sprint 3

Sprint 2 closed on 2026-12-28: PR 3 squashed as `5747c88`, with the four required checks green on `main`.

Checked locally on 2026-12-28 on Linux:

- The code of M02 and M03 was extracted from the published English lessons and applied to one folder, from the end of M00 to the end of M03. The tests that prove a flaw failed before its fix and passed after it. The checker accepted both modules.
- The threat model of M01 was written from the behavior and the code of stage 0.1. Its two diagrams were drawn with Mermaid in Chromium, and not on GitHub.
- The behavior of the session cookie was seen in Chromium 159, on a local address without HTTPS.
- A defect of Stockgate was found and fixed in the three stages: the answer left before the data was saved, so the next request could still see the old data.

Known limits of stage 0.3, which the lessons explain: one password tried against many names passes, the second factor has no recovery, its secret is stored as plain text, and expired sessions stay in the table.

Not verified: the PowerShell commands, which were not run, and the second factor with a real phone application.

## Sprint 4

Sprint 3 closed on 2026-12-28: PR 4 squashed as `1282ea9`, with the four required checks green on `main`.

Checked locally on 2026-12-28 on Linux:

- The code of M04, M05 and M06 was extracted from the published English lessons and applied to one folder, from the end of M03 to the end of M06, with a database that already had data. The tests that prove a flaw failed before its fix and passed after it. The checker accepted M02 to M06 at the end.
- The attacks of M05 were done in Chromium 159, between two ports of the same machine: the script in a comment, the form of another site and the page inside another page. They worked before the fix and stopped after it.
- The attack on the stored passwords now also tries the salt that is stored with each hash, because a fast hash with a salt used to pass.

Known limits of stage 0.5, which the lessons explain: the passwords have a fast hash, the key of the feed is in the code, and old sessions and letters stay in the database. M06 fixes the three in the learner's copy. The finished stage 0.6 arrives in Sprint 5, together with M07.

Not verified: the PowerShell commands, which were not run, and other browsers.

## Sprint 5

Sprint 4 closed on 2026-12-28: PR 5 squashed as `e26a487`, with the four required checks green on `main`.

Checked locally on 2026-12-28 on Linux:

- The code of M07 and M08 was extracted from the published English lessons and applied to one folder, from the end of M06 to the end of M08, with a database and documents of an earlier stage. The documents moved without loss. The tests of the finished stages passed there, and the checker attacked the 22 flaws and found no problem.
- The outgoing client was tested against two local servers with their own certificates: it accepted the right name and refused the certificate of another name.
- The commands of the example pipeline were run one by one, and the file was read by zizmor without a finding. On this day pip-audit knew no flaw in the locked packages, and this answer can change.
- Every official page of the reference was opened. Its examples come from Stockgate or say that they are invented.
- Four attacks became stronger: a whole path and the bar of Windows, a drawing with a script, other names of the same machine, and a log that keeps the password that was tried.

Known limits of stage 1.0, which the lessons explain: a document is not scanned, a change of price or of profile leaves no event, one address can still try many names, and nobody reads the alerts unless a person or a schedule runs them.

Not verified: the PowerShell commands, which were not run, and the example pipeline on GitHub.

## Sprint 6

Sprint 5 closed on 2026-12-28: PR 6 squashed as `f48f175`, with the four required checks green on `main`.

Checked locally on 2026-12-28 on Linux:

- The fixed tests accept the 20 answers of the projects and challenges, and refuse the 20 starts and the 126 planted defects, each with the exact tests expected. CI repeats all of it on Ubuntu, and the answers and starts on Windows.
- Where the start has a flaw, it was also tried by hand against the running service, before and after the correction. The outputs in the solutions come from these runs. The comments project was opened in Chromium.
- The tests of simultaneous requests decide the order themselves. Each was run at least 20 times with the same result.
- The answers of 16 quizzes are proven by running them, and CI repeats this on both systems. The others were reviewed by reading, some with the documentation.
- The people, companies, logs and addresses are invented. Every attack stays on the machine of the learner.

Not verified: the projects and challenges on a Windows machine, step by step as a learner; CI there runs only their tests. No CSV file was opened in a real spreadsheet. Nobody else has followed a project from start to end, and no external person reviewed the model answers. The hours of each project are estimates. Passing the checker does not prove that a service is safe: each page says what the checker does not see.

## Sprint 7

Sprint 6 closed on 2026-12-28: PR 7 squashed as `7d9f286`. The four required checks are green on `main`.

Checked locally on 2026-12-28 on Linux:

- Read in Portuguese: the lessons and answers of M00 to M08 and the reference. Long code examples were cut in this reading, because the checkers and the runs of the earlier sprints cover them. Read in English, during Sprint 6: the projects, quizzes, challenges, questions and mock interviews. Read as samples: two lessons with their answers of M02 and M05 and one of M08, the questions, a project and a reference page in Spanish, and two lessons with their answers of M04 and M07 in English. No mistake that needs a correction was found.
- A comparison of the 142 pages that exist in three languages found the same code, headings, lists and tables. The 2 differences left are a placeholder with a translated name, in one decision record.
- The 81 files of other study guides that this guide links to exist in the published tag of each guide.
- The reference consumer accepts the frozen files of this version and refuses each invalid case in the tests. It reads the content and never executes it.

Two limits of Stockgate 1.0 stay on purpose, and the lessons say so: a change of a price or of a profile leaves no event in the log, and one address can still try many names.

Not verified: the external documentation links were read in the earlier sprints and were not opened again. A site does not use the content yet, so nobody saw it there. No person has followed the guide from start to end, and mistakes may remain in the Spanish and English pages that were not read again.

## Sprint 8

Sprint 7 closed on 2026-12-28: PR 8 squashed as `d5bda17`, with the four required checks green on `main`.

Checked locally on 2026-12-28 on Linux:

- The maintainer chose the symbol A, a shield with a check mark, and the magenta `#C026D3` from a sheet with four symbols and three colors.
- The magenta has a contrast of 4.03:1 with the navy background and 4.30:1 with the light one, so it is used in shapes, not in small text. At 24 pixels, the check mark, the book and the code symbol lose detail.
- The name of the guide is long, so the title of the banner is a little smaller than in the other guides, and the study badges say "Security".
- The 27 shared badges are equal, byte by byte, to the ones in the Learning Hub at the commit recorded in the provenance.
- The README was seen in a simulation of GitHub, on desktop and mobile widths, light and dark. The technical badges were approximations, because their site was not reachable from there.
- The numbers of the technical badges come from the logs of the run on `main` that the README links: 120 repository tests, 256 tests of Stockgate 1.0, 166 proofs of the exercises and 16 proved quizzes.
- The README does not link the Docker, CI/CD and Backend Capstone guides, because their versions 1.0.0 are not published yet.

Not verified by this record: the README on GitHub itself, how each site shows the preview image, which the maintainer uploads in the settings of GitHub, and Windows and Codex Review, which belong to the PR.

## Sprint 9

Sprint 8 closed on 2026-12-28: the maintainer approved the art and the README, and PR 9 was squashed as `e4d43fd`, with the four required checks green on `main`.

Checked on 2026-12-28:

- The README now uses the numbers of that run on `main`: 131 repository tests, 256 tests of Stockgate 1.0, 166 proofs of the exercises and 16 proved quizzes.
- The numbers of the release notes are compared with the curriculum and the assessments, and a test proves that a wrong number is found.
- The description, the website, the MIT license and the 20 topics of the repository match the content and need no change.
- The security policy no longer says that there is no stable release.
- One run on Windows stopped while a copy of Stockgate was starting: the program that waits for the portal read its own request, because the system gave it the port that the portal was going to use. `stockgate/portal.py` now tries again, and a test repeats the case.
- Besides that file and its test, this sprint changes only the presentation, the notes, the records and their checks. The other frozen paths are equal to the ones of `e4d43fd`.

This record is part of the version, so it was written before the tag. The tag, the release and the preview image are checked after the publication, outside this file.

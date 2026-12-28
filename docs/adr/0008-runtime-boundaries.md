# Execution boundaries

[English](0008-runtime-boundaries.md) · [Português](0008-runtime-boundaries.pt-BR.md) · [Español](0008-runtime-boundaries.es.md)

**Status:** proposed in the foundation PR, and accepted only with its authorized squash.

Every lesson can be read without installing anything and shows its commands and results as text. Practice happens on the learner's machine, with Python and a browser. Docker and a database server are not needed. Each lesson states how its example was checked: run in CI, run locally or only analyzed. The result of a tool that asks an online list of known flaws changes with time, so the lesson shows it with a date and it is never a required check.

Attacks on systems of other people, network intrusion, malware, social engineering, cloud security, Kubernetes, mobile applications, certifications and paid services are out of scope. Passing every check does not make a system secure, and the guide says so. There is no simulator, hosted execution, AI grader or AI interviewer.

Changes go through a reviewed ADR, and earlier versions are kept.

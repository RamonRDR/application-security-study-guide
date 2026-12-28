# Specification

[English](specification.md) · [Português](specification.pt-BR.md) · [Español](specification.es.md)

Target: v1.0.0, guide ID `application-security-study-guide`, public under the MIT license. After the guide, a learner can prove a flaw of a web application with a test, fix its cause, show that the attack stopped and explain the risk that remains.

## Scope

- **Included:** threat modeling, injection, sessions, password reset, second factor, access control, XSS, CSRF, applied cryptography, uploads, SSRF, webhooks, dependencies, code analysis, security logs and incident response.
- **Not included:** attacks on systems of other people, network intrusion, malware, social engineering, cloud security, Kubernetes, mobile applications, certifications, macOS and paid services.

## Prerequisites

- **Required:** Python, SQL, HTTP, a first API with FastAPI and automated tests, at a basic level.
- **Helpful:** Git, containers, GitHub Actions and one complete backend project.
- **Tools:** Python 3.12, Git and a current browser. Each lesson can also be read without installing anything.
- **Cost:** none.

## Goals by seniority

These are study goals, not a promise of a job or certification.

- **Junior:** recognizes the common flaws, writes a test that proves one and fixes it.
- **Mid-level:** protects sessions, permissions, uploads and integrations, and explains what a tool does not find.
- **Senior:** models threats, orders them by risk, reviews an inherited service and leads the response to an incident.

## Stages

Each stage works on its own. See [ADR-0005](../../adr/0005-stockgate-project.md).

| Stage | After | What changes |
|---|---|---|
| 0.1 | M00 | The portal works, with every planted flaw open |
| 0.2 | M02 | Input, queries, templates and error messages fixed |
| 0.3 | M03 | Login, sessions and password reset fixed |
| 0.4 | M04 | Permissions by order, function, field and company |
| 0.5 | M05 | Pages protected in the browser |
| 0.6 | M07 | Password storage, secrets, files and integrations fixed |
| 1.0 | M08 | Security log, checks in the pipeline and response plan |

M01 delivers the threat model of the portal and changes no code.

## Planned curriculum

| ID | Module | Entries |
|---|---|---:|
| M00 | Getting Started | 7 |
| M01 | Threat Modeling | 8 |
| M02 | Input & Injection | 8 |
| M03 | Identity & Sessions | 8 |
| M04 | Access Control | 8 |
| M05 | Browser Defenses | 7 |
| M06 | Cryptography & Secrets | 7 |
| M07 | Files & Integrations | 8 |
| M08 | Verification & Response | 7 |
| M09 | Practical Projects | 8 |
| M10 | Security Reference | 12 |
| M11 | Practice & Technical Interviews | 8 |

Total: 96 planned entries (68 lessons, 8 projects, 12 reference categories, 8 assessment chapters). The [manifest](../../../curriculum/manifest.json) says which ones are published.

## Projects

- Junior: Search without Injection. Prove and close the SQL injection in the search of a small catalog.
- Junior: Orders Only for Their Owner. Make every route of an order service check who owns the order.
- Junior: Comments without Scripts. Show comments as text in every place of a page and add a policy as a second defense.
- Mid-level: Password Reset Service. Build a password reset that resists guessing, reuse and discovery of names.
- Mid-level: Document Upload. Receive, keep and deliver documents without trusting their name, type or size.
- Mid-level: Signed Webhook Receiver. Receive signed notices, refuse old and repeated ones and change the key without losing any.
- Senior: Inherited Service Review. Review a service that you did not write, report its flaws by risk and fix the worst ones.
- Senior: Incident, from Alert to Report. Rebuild an attack from the logs, contain it, close the flaw and write the report.

Standard profile: 36 quizzes (12/12/12), 12 challenges (4/4/4), 24 technical questions (8/8/8), 8 projects (3/3/2) and 3 mock interviews (1/1/1; 30/45/60 minutes), ordered Junior/Mid-level/Senior. That is 75 assessment records plus 8 projects. Languages do not multiply counts, and difficulty is recorded separately from recommended seniority.

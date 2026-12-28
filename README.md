# Application Security Study Guide

[English](README.md) · [Português](docs/localized/README.pt-BR.md) · [Español](docs/localized/README.es.md)

<div align="center">

### Study. Understand. Practice.

<img src="docs/assets/learning-hub/banner.png" alt="Ramon Rodriguez Learning Hub, Application Security Study Guide. Magenta shield with a check mark inside cyan code braces and hexagon, with an open book. Study. Understand. Practice." width="100%" />

<p align="center"><strong>Choose your language</strong><br/><sub>Available in 3 languages</sub></p>
<p align="center">
  <a href="README.md"><img src="docs/assets/language-badges/language-en-v2.svg" alt="English (EN)" width="207" height="34" /></a>
  <a href="docs/localized/README.pt-BR.md"><img src="docs/assets/language-badges/language-pt-br-v2.svg" alt="Português do Brasil (PT-BR)" width="207" height="34" /></a>
  <a href="docs/localized/README.es.md"><img src="docs/assets/language-badges/language-es-v2.svg" alt="Español (ES)" width="207" height="34" /></a>
</p>

<!-- learning-hub:start -->
<p align="center"><strong>Ramon Rodriguez Learning Hub</strong><br/><sub>Study. Understand. Practice.</sub></p>
<p align="center"><a href="https://github.com/RamonRDR/learning-hub/blob/main/README.md"><img src="docs/assets/learning-hub/badge-en.svg" alt="Explore Learning Hub" width="207" height="34" /></a></p>
<p align="center">
  <a href="https://github.com/RamonRDR/python-study-guide/blob/main/README.md"><img src="docs/assets/learning-hub/study-python-en.svg" alt="Study Python" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/git-study-guide/blob/main/README.md"><img src="docs/assets/learning-hub/study-git-en.svg" alt="Study Git" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/sql-study-guide/blob/main/README.md"><img src="docs/assets/learning-hub/study-sql-en.svg" alt="Study SQL" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/terminal-cli-study-guide/blob/main/README.md"><img src="docs/assets/learning-hub/study-terminal-en.svg" alt="Study Terminal" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/http-api-study-guide/blob/main/README.md"><img src="docs/assets/learning-hub/study-http-api-en.svg" alt="Study HTTP &amp; API" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/fastapi-study-guide/blob/main/README.md"><img src="docs/assets/learning-hub/study-fastapi-en.svg" alt="Study FastAPI" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/software-testing-study-guide/blob/main/README.md"><img src="docs/assets/learning-hub/study-software-testing-en.svg" alt="Study Software Testing" width="207" height="34" /></a>
  <a href="README.md" title="Current guide"><img src="docs/assets/learning-hub/study-application-security-en.svg" alt="Study Application Security (Current guide)" width="207" height="34" /></a>
  <br/><sub>Current guide: Application Security</sub>
</p>
<p align="center"><a href="docs/specs/project-foundation/overlap-map.md">What the other guides already teach</a></p>
<!-- learning-hub:end -->

<p align="center"><sub>Created and maintained by Ramon Rodriguez</sub></p>
<p align="center">
  <a href="https://www.linkedin.com/in/ramon-e-rodriguez/"><img alt="LinkedIn" src="https://img.shields.io/badge/LinkedIn-0A66C2" /></a>
  <a href="https://ramonrodriguez.com.br/"><img alt="Portfolio" src="https://img.shields.io/badge/Portfolio-334155" /></a>
  <a href="https://rdrlabs.com.br/"><img alt="RDR Labs" src="https://img.shields.io/badge/RDR%20Labs-0F766E" /></a>
  <a href="https://github.com/RamonRDR"><img alt="GitHub" src="https://img.shields.io/badge/GitHub-24292F" /></a>
</p>

<hr />

<!-- technical-badges:start -->
<p align="center"><strong>Technology &amp; Continuous Integration</strong></p>
<p align="center">
  <a href=".github/workflows/quality.yml"><img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-3776AB" /></a>
  <a href="docs/adr/0010-platform-compatibility.md"><img alt="CI runners Ubuntu · Windows" src="https://img.shields.io/badge/CI%20runners-Ubuntu%20%C2%B7%20Windows-334155" /></a>
  <a href="LICENSE"><img alt="License MIT" src="https://img.shields.io/badge/License-MIT-2E7D32" /></a>
  <a href="https://github.com/RamonRDR/application-security-study-guide/actions/workflows/quality.yml"><img alt="GitHub Actions Quality" src="https://github.com/RamonRDR/application-security-study-guide/actions/workflows/quality.yml/badge.svg?branch=main" /></a>
</p>

<hr />

<p align="center"><strong>Tools &amp; Dependencies</strong></p>
<p align="center">
  <a href="stockgate/requirements/runtime.in"><img alt="FastAPI 0.169.1" src="https://img.shields.io/badge/FastAPI-0.169.1-176B87" /></a>
  <a href="stockgate/requirements/runtime.in"><img alt="Jinja2 3.1.6" src="https://img.shields.io/badge/Jinja2-3.1.6-176B87" /></a>
  <a href="stockgate/requirements/runtime.in"><img alt="Uvicorn 0.58.0" src="https://img.shields.io/badge/Uvicorn-0.58.0-176B87" /></a>
  <a href="stockgate/1.0/app/database.py"><img alt="SQLite comes with Python" src="https://img.shields.io/badge/SQLite-comes%20with%20Python-176B87" /></a>
  <a href="docs/adr/0003-dependency-policy.md"><img alt="Actions full commit SHA" src="https://img.shields.io/badge/Actions-full%20commit%20SHA-176B87" /></a>
</p>

<hr />

<p align="center"><strong>Testing &amp; Execution</strong></p>
<p align="center">
  <a href="https://github.com/RamonRDR/application-security-study-guide/actions/runs/52395621959"><img alt="Repository tests 120 PASS" src="https://img.shields.io/badge/Repository%20tests-120%20PASS-2E7D32" /></a>
  <a href="https://github.com/RamonRDR/application-security-study-guide/actions/runs/52395621959"><img alt="Stockgate 1.0 tests 256 PASS" src="https://img.shields.io/badge/Stockgate%201.0%20tests-256%20PASS-2E7D32" /></a>
  <a href="https://github.com/RamonRDR/application-security-study-guide/actions/runs/52395621959"><img alt="Exercise proofs 166 PASS" src="https://img.shields.io/badge/Exercise%20proofs-166%20PASS-2E7D32" /></a>
  <a href="https://github.com/RamonRDR/application-security-study-guide/actions/runs/52395621959"><img alt="Proved quizzes 16 PASS" src="https://img.shields.io/badge/Proved%20quizzes-16%20PASS-2E7D32" /></a>
</p>

<hr />

<p align="center"><strong>Documentation &amp; Repository Integrity</strong></p>
<p align="center">
  <a href="docs/curriculum.md"><img alt="Documentation EN · PT-BR · ES" src="https://img.shields.io/badge/Documentation-EN%20%C2%B7%20PT--BR%20%C2%B7%20ES-176B87" /></a>
  <a href="https://github.com/RamonRDR/application-security-study-guide/actions/runs/52395621959"><img alt="Curriculum PASS" src="https://img.shields.io/badge/Curriculum-PASS-2E7D32" /></a>
  <a href="docs/learning-hub/handoff.md"><img alt="Integration contract schema 1" src="https://img.shields.io/badge/Integration%20contract-schema%201-176B87" /></a>
</p>

<hr />

<p align="center"><strong>Engineering &amp; Development</strong></p>
<p align="center">
  <a href="projects/search-without-injection/README.md"><img alt="Practical projects 8" src="https://img.shields.io/badge/Practical%20projects-8-A21CAF" /></a>
  <a href="reference/README.md"><img alt="Reference entries 100" src="https://img.shields.io/badge/Reference%20entries-100-A21CAF" /></a>
  <a href="docs/specs/project-foundation/specification.md"><img alt="SDD Specifications" src="https://img.shields.io/badge/SDD-Specifications-A21CAF" /></a>
</p>

<sub>Verified snapshot: <a href="https://github.com/RamonRDR/application-security-study-guide/actions/runs/52395621959">GitHub Actions run 52395621959</a>, main d5bda17, tree aecb788f, 2026-12-28 UTC. The numbers are from that run on Ubuntu, not live. On Windows, the planted defects of the exercises do not run. The groups are different: do not add them.</sub>
<!-- technical-badges:end -->

</div>

A free, independent guide to defensive application security for backend developers, in English, Portuguese and Spanish. You receive a portal with planted flaws. You prove each flaw with a test, fix its cause and show that the attack stopped, always on your own machine. The project is Stockgate, the supplier portal of a fictional company, with Python, FastAPI and SQLite.

> **Warning:** the `stockgate` folder and the exercises have flaws on purpose. Run them only on your machine, never publish them, and never test a system without the permission of its owner.

**Status:** in development. The 12 modules are published, and version 1.0.0 is not released yet.

## How to study

Start with M00 and follow the order of the table below. The [full curriculum](docs/curriculum.md) lists every entry. You work on your own copy of the first portal, which has 22 flaws, and make it safer lesson by lesson. The `stockgate` folder has the finished code of seven stages, so you can compare it with yours or start again from any point. After a fix, a [checker](practice/check.py) attacks your copy and then uses it in the normal ways, because a defense that breaks the portal is not a fix. Only then open the answers of the module.

After the lessons, use M09 for the projects, M10 to look things up, and M11 for quizzes, challenges and mock interviews.

## Prerequisites

You need the basics of Python, SQL, HTTP, FastAPI and automated tests. The guide does not teach them again: the page [What the other guides already teach](docs/specs/project-foundation/overlap-map.md) says where to review each one. Git, containers and GitHub Actions help in a few lessons.

To do the exercises, you need Python 3.12 or newer, Git and a current browser. [Preparing the Environment](modules/m00/preparing-the-environment/README.md) shows each step. SQLite comes with Python, so there is no database server to install. No account or paid service is needed, and the data is fictional. You can also read every lesson without installing anything.

CI attacks every stage of Stockgate and tests the exercises on Ubuntu and Windows. The lessons were followed step by step only on Linux, and macOS was not tested. No checker proves that a system is safe: each one only looks for the flaws that it knows.

## Learning roadmap

<table align="center">
<thead><tr><th scope="col">ID</th><th scope="col">Module</th><th scope="col">First entry</th><th scope="col">Entries</th></tr></thead>
<tbody>
  <tr><td>M00</td><td>Getting Started</td><td><a href="modules/m00/what-is-application-security/README.md">What Application Security Is</a></td><td align="right">7</td></tr>
  <tr><td>M01</td><td>Threat Modeling</td><td><a href="modules/m01/what-is-worth-protecting/README.md">What Is Worth Protecting</a></td><td align="right">8</td></tr>
  <tr><td>M02</td><td>Input &amp; Injection</td><td><a href="modules/m02/data-that-becomes-code/README.md">Data That Becomes Code</a></td><td align="right">8</td></tr>
  <tr><td>M03</td><td>Identity &amp; Sessions</td><td><a href="modules/m03/limiting-password-guesses/README.md">Limiting Password Guesses</a></td><td align="right">8</td></tr>
  <tr><td>M04</td><td>Access Control</td><td><a href="modules/m04/the-order-of-someone-else/README.md">The Order of Someone Else</a></td><td align="right">8</td></tr>
  <tr><td>M05</td><td>Browser Defenses</td><td><a href="modules/m05/what-the-browser-trusts/README.md">What the Browser Trusts</a></td><td align="right">7</td></tr>
  <tr><td>M06</td><td>Cryptography &amp; Secrets</td><td><a href="modules/m06/choosing-the-right-tool/README.md">Hash, Signature or Encryption</a></td><td align="right">7</td></tr>
  <tr><td>M07</td><td>Files &amp; Integrations</td><td><a href="modules/m07/receiving-files/README.md">Receiving Files</a></td><td align="right">8</td></tr>
  <tr><td>M08</td><td>Verification &amp; Response</td><td><a href="modules/m08/tools-that-read-code/README.md">Tools That Read Code</a></td><td align="right">7</td></tr>
  <tr><td>M09</td><td>Practical Projects</td><td><a href="projects/search-without-injection/README.md">Search without Injection</a></td><td align="right">8</td></tr>
  <tr><td>M10</td><td>Security Reference</td><td><a href="reference/threats-and-risk/README.md">Threats and Risk</a></td><td align="right">12</td></tr>
  <tr><td>M11</td><td>Practice &amp; Technical Interviews</td><td><a href="quizzes/junior/README.md">Junior Quiz</a></td><td align="right">8</td></tr>
</tbody>
</table>

Modules: 12 · Entries: 96 · Projects: 8 · Quizzes: 36 · Challenges: 12 · Interview questions: 24 · Mock interviews: 3

## Practice and interviews

- **Projects:** [Search without Injection](projects/search-without-injection/README.md) is the first of eight, each with a rubric and a separate solution.
- **Quizzes:** [Junior](quizzes/junior/README.md) · [Mid-level](quizzes/mid/README.md) · [Senior](quizzes/senior/README.md)
- **Challenges:** [twelve flawed services to repair](challenges/README.md), with a checker.
- **Interviews:** [technical questions](interviews/questions/README.md) and mock interviews: [Junior](interviews/mocks/junior/README.md) · [Mid-level](interviews/mocks/mid/README.md) · [Senior](interviews/mocks/senior/README.md)

The levels are study goals, not a promise of a job or a certification.

## Visual identity

The [V1 visual identity](docs/assets/learning-hub/README.md) has the mark, the credits and the downloads.

## More about the guide

- [Roadmap](docs/roadmap.md)
- [Handoff to Learning Hub](docs/learning-hub/handoff.md)
- [Specification](docs/specs/project-foundation/specification.md)
- [What the other guides already teach](docs/specs/project-foundation/overlap-map.md)
- [Contributing](CONTRIBUTING.md)
- [MIT License](LICENSE)

Ramon Rodriguez maintains this independent project. Nortefrio, the suppliers and the people of the examples are invented.

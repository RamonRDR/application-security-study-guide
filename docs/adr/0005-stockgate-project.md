# Stockgate, its stages and its flaws

[English](0005-stockgate-project.md) · [Português](0005-stockgate-project.pt-BR.md) · [Español](0005-stockgate-project.es.md)

**Status:** proposed in the foundation PR, and accepted only with its authorized squash.

One project crosses the whole guide: Stockgate, the supplier portal of a fictional company. Suppliers log in, see their orders, comment and send documents. It has seven stages, 0.1 to 0.6 and 1.0. Each one is a complete copy in its own folder, `stockgate/<stage>`, that works and passes its own tests. A finished stage is the solution of its modules and the starting point of the next ones.

Stage 0.1 has every planted flaw open. The file [flaws.json](../../stockgate/flaws.json) gives each flaw an ID, the module that teaches it, the stage that fixes it and its category in the OWASP Top 10 of 2025. The file [attacks.py](../../stockgate/attacks.py) has one attack for each flaw. The check runs every attack against every stage: it must work while the flaw is open and must fail once it is fixed. The tests of each stage prove that the portal still does its job after the fix.

The copies repeat code on purpose, so that a learner reads one folder and not a history of patches. The list names the flaws that the guide planted. It does not promise that the portal has no other one.

Stockgate uses SQLite and server-rendered pages, so that everything runs the same on Linux and Windows without a server to install, and so that the browser defenses have real pages to protect. It does not copy the inventory projects of the other guides.

Changes go through a reviewed ADR, and earlier versions are kept.

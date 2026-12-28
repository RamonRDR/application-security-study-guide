# Safe execution of attacks

[English](0004-safe-execution.md) · [Português](0004-safe-execution.pt-BR.md) · [Español](0004-safe-execution.es.md)

**Status:** proposed in the foundation PR, and accepted only with its authorized squash.

This guide teaches defense, and shows an attack only to prove that a flaw is real and that its fix works. Every attack is small, commented, published with its fix and aimed at Stockgate on the learner's own machine. The portal listens on `127.0.0.1` and refuses any other machine or name, in every stage. A flaw that could give control of the learner's machine is kept in a limited form: a template runs in a sandbox, and an upload never writes outside its folder. The guide has no tool for mass attacks, no evasion, no real target and no malware. The first lessons explain permission: testing a system without the permission of its owner can be a crime.

People, companies, passwords and keys are invented and protect nothing. Each planted flaw is marked in the code with its ID. CI runs only the fixed code tracked in this repository, never learner code, with read-only permission, and each attack has a disposable data folder.

Changes go through a reviewed ADR, and earlier versions are kept.

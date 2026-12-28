# Incident, from Alert to Report

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Rebuild an attack from the logs, contain it, close the flaw and write the report.

**Level:** Senior · **Time:** 8-10 hours · **Before:** [Responding to an Incident](../../modules/m08/responding-to-an-incident/README.md)

## Context

A club of cafés gives points to its members, who can send them to each other. The people of one household share a login and choose a profile. The tills of the cafés use keys. At 07:55 of September 15, 2026, an alert arrives: a member who joined yesterday received 1570 points from 4 members.

You are on duty, and you open it at 08:05. Somebody already copied the evidence: the security log of the last two days, the database as it was at that moment, and the text of the alert. The people and the addresses are invented, and the hours are in UTC.

An alert is a beginning, and not a conclusion. It can count an honest person and forget one who was reached. You will rebuild what happened, stop it, close the flaw that allowed it, and explain it to the people who trusted the club.

## Requirements

1. Fill in `timeline.json`. `account` is the account that attacked, and `addresses` are the ones that it used. `first_switch` is the hour of the first time that it entered a profile of another household, and `last_action` is the hour of the last event of the attack. Copy the hours as they are in the log.
2. In the same file, `reached` are the names of the members whose profile was entered, `points` is how many points each one lost in the attack, without who lost none, and `keys` are the numbers of the keys that the attack created.
3. Complete `contain` in `app/contain.py`. For each name, it ends the open sessions that this member opened, the open sessions that are using the profile of this member, and the keys of this member. Nobody else is disturbed.
4. It deletes no row: it writes the hour in `ended`, and does not touch one that had already ended. It writes an event `contained` for each member, with the name in `member`. With an unknown name, it raises `LookupError` with a text that has the name, and changes nothing.
5. Close the flaw in `app/main.py`. An account enters only its own profile and the ones of its household. For any other, the answer is the one of a profile that does not exist, 404 and `No such profile`, and the event `switch_refused` is written, with the number in `asked`.
6. Write `report.md`, in any language, from the template. Every hour has a source, and what the log cannot say has its own list.

## Start

Run both commands in the folder of the guide, with the environment of your Stockgate active. The first one creates the project beside the guide. The second one checks it as many times as you want, and never changes it:

```bash
python practice/exercise.py start m09/incident-from-alert-to-report ../incident-from-alert-to-report
python practice/exercise.py check m09/incident-from-alert-to-report ../incident-from-alert-to-report
```

The folder `evidence` has `alert.txt`, `events.jsonl` and `club.sql`. Only read it. In each event, `account` is who logged in and `member` is the profile in use. An event with `key` came from a key, and has no account. Follow a value with a few lines of Python:

```python
import json
for line in open("evidence/events.jsonl", encoding="utf-8"):
    if "192.0.2.21" in json.loads(line).values():
        print(line, end="")
```

`python -m app` starts the service at `http://127.0.0.1:8010` with a copy of the database in `data`, and `python -m app.contain data NAME` works on this copy. Run the service once before the first containment, and delete `data` to go back to 08:05. The login belongs to another service. In this copy only, the text of a session is `practice-s01` to `practice-s09`, in the order of the table, and the text of a key is `practice-k1` to `practice-k4`.

## What the checker sees

The checker compares `timeline.json` with the facts, contains some members in a copy of the data, and tries every session and key afterwards. It also tries to enter profiles of other people, and changes profiles inside a household.

It does not know which names you would contain in real life, or in which order. It looks for a forgotten `TODO` in `report.md` and reads nothing else there. Ask a colleague to read the report without your help, and then compare with the [solution](solution/README.md).

## Rubric

| Criterion | Needs work | Good | Very good |
|---|---|---|---|
| Reconstruction | Follows only the alert or one address | Follows the account, the addresses and the key | Explains why each honest event is not part of it |
| Certainty | Guesses appear as facts | Proven, probable and unknown are apart | Says which new record would answer the unknown |
| Containment | Something stays open, or everyone goes out | The reached ones and the attacker, with the evidence kept | Says what it cost to honest people, and who warned them |
| Cause and actions | A person is guilty, or "be careful" | A cause in the system, and actions with an owner and a date | Each action would have prevented or shortened this incident |

## Extensions

1. Write the rule of an alert that would have spoken at the first visit, and try it with the two days of the log. Whom does it disturb?
2. How do you give the points back, if `mauro` already spent a part of them?

---

[Guide](../../README.md) · [Solution](solution/README.md) · [Previous: Inherited Service Review](../inherited-service-review/README.md)

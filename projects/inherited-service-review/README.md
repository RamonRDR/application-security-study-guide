# Inherited Service Review

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Review a service that you did not write, report its flaws by risk and fix the worst ones.

**Level:** Senior · **Time:** 8-10 hours · **Before:** [Ordering by Risk](../../modules/m01/ordering-by-risk/README.md), [Tools That Read Code](../../modules/m08/tools-that-read-code/README.md)

## Context

Three small companies share meeting rooms, and a service takes care of the bookings, the codes of the doors and the invoices. The developer who wrote it left last week. You receive the code, a page of notes called `HANDOVER.md`, and a question from the house: "can we go on with it, and what do we correct first?"

The service has eleven files and works. It has more than eight flaws, of very different risk, and also some code that looks wrong and is right. The notes are honest, and they are not all true.

You have two days. This is not enough for everything, and the house knows it. The result is a review that a person without code can read, and the correction of the worst flaws.

## Requirements

1. Write `review.md`, in any language, from the template. Each finding has a proof, who can use it and what they reach, the risk with a reason, and a decision. The most urgent comes first.
2. A proof is a request and its answer, or a line of the code when a request cannot show it. "The scanner says so" is not a proof.
3. Say what looks wrong and is right, and why, so that the next person does not "correct" it.
4. Say what stays open, with a reason, a person who accepts it and a date, and what you did not look at.
5. Correct every flaw that lets someone act as another person or with more power, or read or change what belongs to another person or company. A refusal of something that exists and belongs to someone else is a 404.
6. The table of routes in `HANDOVER.md` is right, and stays true for everyone after your correction. Fields that the page does not use may leave.
7. `create_app(folder)` goes on starting without any setting in the environment.

## Start

Run both commands in the folder of the guide, with the environment of your Stockgate active. The first one creates the project beside the guide. The second one checks it as many times as you want, and never changes it:

```bash
python practice/exercise.py start m09/inherited-service-review ../inherited-service-review
python practice/exercise.py check m09/inherited-service-review ../inherited-service-review
```

In the new folder, `python -m app` starts the service at `http://127.0.0.1:8010`, and Ctrl+C stops it. What it saves stays in the folder `data`. Stop the service and delete this folder to begin again.

The people are `ines` (company Serra), `tomas` (company Vale) and `rita`, the manager. Their passwords for practice are in `app/database.py`. In another terminal, with the same environment, open Python and enter as Ines:

```python
import httpx2
web = httpx2.Client(base_url="http://127.0.0.1:8010")
token = web.post("/login", json={"name": "ines", "password": "lamp near window"}).json()["token"]
web.headers["Authorization"] = "Bearer " + token
print(web.get("/members/me").text)
```

Do not correct anything on the first day. Read the notes, draw who may do what, and follow each route from the request to the database. Write each doubt down, and try it. Bandit, from [Tools That Read Code](../../modules/m08/tools-that-read-code/README.md), is welcome: decide about each of its warnings.

## What the checker sees

The checker attacks only the flaws of requirement 5, and then uses the service as the three people do. Its tests begin with `test_act`, `test_read` and `test_change`. It would tell you what you did not find, so finish the table of your review before you run it, and note what it adds.

It does not read `review.md`: it only looks for a forgotten `TODO`. The smaller flaws, the order and the reasons are judged with the rubric, better by a colleague than by you. The [solution](solution/README.md) has a complete example.

## Rubric

| Criterion | Needs work | Good | Very good |
|---|---|---|---|
| Findings | Less than six, or without proof | Eight or more, each with a proof that another person can repeat | Also what the notes say wrong, and what has to be asked outside the code |
| Order | By type, or everything is high | By impact and ease, with a reason in each line | The reasons convince a person who disagrees |
| Restraint | Reports or rewrites code that is right | Names what looks wrong and is right | Leaves a short reason for the next reader |
| Correction | A flaw of requirement 5 stays, or a route stopped working | All of them closed and the routes work | Small changes, one cause in each |
| Open items | Forgotten or "later" | Each has a reason, a person and a date | Says what would change the decision before the date |

## Extensions

1. The house asks: "was any of this used against us?" What can you answer, and where do you look?
2. You may add only one automatic check to this service, to run at each change. Which one?

---

[Guide](../../README.md) · [Solution](solution/README.md) · [Previous: Signed Webhook Receiver](../signed-webhook-receiver/README.md) · [Next: Incident, from Alert to Report](../incident-from-alert-to-report/README.md)

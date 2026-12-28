# Password Reset Service

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Build a password reset that resists guessing, reuse and discovery of names.

**Level:** Mid-level · **Time:** 6-8 hours · **Before:** [Safe Password Reset](../../modules/m03/safe-password-reset/README.md), [Numbers Nobody Can Guess](../../modules/m06/numbers-nobody-can-guess/README.md)

## Context

A music school has a login and no way to recover a password. Today the students call the office, and the office changes the password by phone, for anyone who knows a name. You will write the reset, from the request to the new password.

The login, the hash of the passwords and the outbox are ready. The tables and `app/reset.py` are yours. The page that reads the link belongs to another team, so you write only the API.

There is a difference from the portal. The office tells that some students ask for links in the name of others, as a joke. Your limit has to protect the mailbox, and it cannot leave the owner without a way to enter.

## Requirements

1. `POST /reset/request` with `{"name"}` always answers 202 with the same body, for a name that exists or not, also above the limit.
2. The route calls `ask(db, name)`, which does the same commands in the database for every name and sends nothing. After the answer, `deliver(db, outbox, now)` does the rest and uses `outbox.send_link(name, token)`.
3. A token has at least the size of `secrets.token_urlsafe(32)`. Nothing in the folder of the data has the token, except the practice outbox.
4. A link works for 30 minutes, and at 30 minutes it stops. It changes the password once.
5. A person has at most 3 links that work. Above this, nothing is sent. A new request never cancels a link that was sent, so whenever the limit stops a message, there is a link in the mailbox that works. The old password also goes on working until the change.
6. `POST /reset/confirm` with `{"token"}` answers 200 and `{"seconds"}`, the time that is left, and does not use the link.
7. `POST /reset/password` with `{"token", "password"}` answers 204. It ends all the sessions of the person, cancels the other links of the person, and calls `outbox.send_warning(name)`. Nobody else notices. A password with less than 12 characters receives 422 and does not waste the link.
8. A wrong, old or used token receives 400 in both routes. After 10 of them in 15 minutes, counted together, this address receives 429 with `Retry-After`, even with a good token. Refusals with 429 are not counted. Other addresses notice nothing.
9. The time comes from `request.app.state.clock()`, and the cost of the hash from `request.app.state.cost`, because the checker changes both.

## Start

Run both commands in the folder of the guide, with the environment of your Stockgate active. The first one creates the project beside the guide. The second one checks it as many times as you want, and never changes it:

```bash
python practice/exercise.py start m09/password-reset-service ../password-reset-service
python practice/exercise.py check m09/password-reset-service ../password-reset-service
```

In the new folder, `python -m app` starts the service at `http://127.0.0.1:8010`, and Ctrl+C stops it. What it saves stays in the folder `data`. Stop the service and delete this folder to begin again.

The messages are in `data/outbox.jsonl`. The people are `ines`, `tomas` and `rita`, and their passwords for practice are in `app/database.py`. If you change the tables, delete `data`. Begin with a drawing of the life of a link: which events create it, end it or leave it as it is. Then write the tables.

## What the checker sees

The checker walks the whole way, moves the clock, asks in the name of others every five minutes for one hour, and compares the commands of `ask` for two names. It looks for the token inside the files.

It does not measure real time, and it does not send two requests at the same moment with one link. Explain to yourself, with your code open, why the second one fails. The [solution](solution/README.md) has our explanation.

## Rubric

| Criterion | Needs work | Good | Very good |
|---|---|---|---|
| Discovery of names | The body or the status is different | Same answer, and the search for the name comes after it | Says which differences of time could still exist |
| Life of the link | Some event leaves an old link open | Time, use and change of password end it | One command decides between two simultaneous uses |
| Limits | A stranger can close the door of the owner | The owner always has a link | The numbers have a reason, and you can say which one |
| Secrets | The token is in the database or in a log | Only the hash is saved | You can say why a fast hash is enough here |

## Extensions

1. Someone sends a million requests with invented names. What fills up, and what do you add?
2. The school will add a second factor. What does the reset do with it?

---

[Guide](../../README.md) · [Solution](solution/README.md) · [Previous: Comments without Scripts](../comments-without-scripts/README.md) · [Next: Document Upload](../document-upload/README.md)

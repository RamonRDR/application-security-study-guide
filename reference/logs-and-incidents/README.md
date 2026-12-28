# Logs and Incidents

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

What to write down, whom to warn and what to do, in order, when something went wrong.

## Security Event Log

Records what happened, when, from where and to whom, in one line of JSON for each event.

**Form**

```json
{"at": "time in UTC", "event": "name of the event", "who": "person", "from": "address"}
```

**Example**

```json
{"at": "2026-12-28T19:44:12+00:00", "event": "login_accepted", "who": "ana", "from": "127.0.0.1"}
```

**Caution:** Never write a password, a code, a token or the text of a form. People type the password in the field of the name, so write a name only when it exists.

**Learn:** [Events Worth an Alert](../../modules/m08/events-worth-an-alert/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

## Error Reference

Gives the visitor a short sentence and a random reference, while the details stay in the log under the same reference.

**Form**

```text
visitor: Something went wrong. Reference: 8 random characters
log:     the same reference, the address and the whole error
```

**Example**

```python
reference = secrets.token_hex(4)
record(request, "internal_error", reference=reference)
log.exception("error %s in %s %r", reference, request.method, request.url.path)
```

**Caution:** Handle it in one place for every unexpected error. Write a text of the visitor with `%r`, or in JSON, so that a line break does not create a false line in the log.

**Learn:** [Errors That Say Too Much](../../modules/m02/errors-that-say-too-much/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html)

## Alert Rule

Turns events into a sentence that a person can act on: a story of an attack, a number, a time and a first action.

**Form**

```text
when N events of this kind happen in M minutes: who or where, and what to do first
```

**Example**

```python
tries = sum(event in refused for event in group)
if group[-1]["event"] == "login_accepted" and tries >= 4:
    found.append(f"{name} entered after {tries} refused logins. Ask {name} by another channel, and end the sessions")
```

**Caution:** A low number warns about honest mistakes every day, and people stop reading. Test the rule with an attack on your own machine and with a normal day.

**Learn:** [Events Worth an Alert](../../modules/m08/events-worth-an-alert/README.md) · [Documentation](https://top10.owasp.org/2025/A09_2025-Security_Logging_and_Alerting_Failures/)

## Data Retention

Deletes data that has no use any more. What the system does not keep, nobody can copy.

**Form**

```sql
DELETE FROM table WHERE at <= :now - :time_to_keep
```

**Example**

```python
LETTERS_LAST = 30 * 24 * 60 * 60
db.execute("DELETE FROM mail WHERE at <= ?", (now - LETTERS_LAST,))
```

**Caution:** A time limit that no code applies does not exist. The logs and the backups need one too, and a law may ask you to keep some data: decide with whoever answers for this.

**Learn:** [Keeping Less Personal Data](../../modules/m06/keeping-less-personal-data/README.md) · [Documentation](https://csrc.nist.gov/pubs/sp/800/122/final)

## security.txt

A file at a known address that tells a person who found a flaw where to report it.

**Form**

```text
https://portal.example/.well-known/security.txt

Contact: required, one or more
Expires: required, only one
Policy:  optional, the page with the rules
```

**Example**

```text
Contact: mailto:security@nortefrio.example
Expires: 2027-06-30T00:00:00Z
Policy: https://nortefrio.example/security
```

**Caution:** The example is invented. After the date of `Expires`, people should not trust the file, so put its renewal in a calendar. An address that nobody reads is worse than none.

**Learn:** [Receiving a Report](../../modules/m08/receiving-a-report/README.md) · [Documentation](https://datatracker.ietf.org/doc/html/rfc9116)

## Evidence Copy

Copies the logs and the database before anything changes, and writes the hash of each copy, so that you can show later that it is the same.

**Form**

```text
copy, calculate the hash, write the time and who copied, keep it where the system cannot write
```

**Example**

```bash
python -c "import sqlite3; sqlite3.connect('data/stockgate.db').execute('VACUUM INTO ?', ('copy.db',))"
python -c "import hashlib, sys; [print(hashlib.sha256(open(n, 'rb').read()).hexdigest(), n) for n in sys.argv[1:]]" copy.db
```

**Caution:** `VACUUM INTO` makes a consistent copy, and deleted rows do not go with it. If they matter, stop the portal and copy the file itself. The copy has personal data: limit who reads it.

**Learn:** [Responding to an Incident](../../modules/m08/responding-to-an-incident/README.md) · [Documentation](https://www.sqlite.org/lang_vacuum.html)

## Incident Containment

Chooses the smallest action that stops the damage now, before the search for the cause ends.

**Form**

```text
what happened | first action | what it costs
```

**Example**

```text
the account of a person is in use | end the sessions, ask for a new password | the person enters again
the key of the feed is known      | take it out of STOCKGATE_FEED_KEYS, restart | the accounting system waits
nobody knows how they entered     | stop the portal | the suppliers do not see their orders
```

**Caution:** Copy the evidence first when it takes minutes. Write the time of each action, because the report needs it and memory fails.

**Learn:** [Responding to an Incident](../../modules/m08/responding-to-an-incident/README.md) · [Documentation](https://csrc.nist.gov/pubs/sp/800/61/r3/final)

## Blameless Incident Report

Tells what happened, why the system allowed it and what will change, without a guilty person.

**Form**

```text
summary, times, what was reached, cause, what helped, what delayed
actions: what, owner, date
```

**Example**

```text
proven:   the login of Ana was accepted after 6 refusals
probable: someone guessed the password
unknown:  which orders were read, because the log does not record allowed reads
action:   ask for a second factor | owner: the team of the portal | 2027-01-15
```

**Caution:** The example is invented. Separate what is proven from what is probable. "Someone was careless" is not a cause: ask what let one mistake reach the data.

**Learn:** [Responding to an Incident](../../modules/m08/responding-to-an-incident/README.md) · [Documentation](https://sre.google/sre-book/postmortem-culture/)

---

[Guide](../../README.md) · [Reference](../README.md) · [Previous: Dependencies and Tools](../dependencies-and-tools/README.md) · [Next: Review Checklists](../review-checklists/README.md)

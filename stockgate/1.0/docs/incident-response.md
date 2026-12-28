# What to do in an incident

Read this once on a calm day. In an incident, follow the order and write down the time of each step.

## 1. Who decides

| Role | Does | Who |
| --- | --- | --- |
| Lead | Decides the next step and keeps the list of times. Does not fix | Write a name and a phone |
| Repair | Contains, looks for the cause, fixes | Write a name and a phone |
| Contact | Talks with suppliers, the carrier, the managers and the lawyer | Write a name and a phone |

## 2. Keep the evidence

Copy before you change anything. Copy the folder `data/events` and the database to a place where the portal cannot write, and save the hash of each copy:

```text
python -c "import sqlite3; sqlite3.connect('data/stockgate.db').execute('VACUUM INTO ?', ('copy.db',))"
python -c "import hashlib, sys; [print(hashlib.sha256(open(n, 'rb').read()).hexdigest(), n) for n in sys.argv[1:]]" copy.db
```

The copy has personal data. Give access only to who works on the incident, and delete it when the case ends.

## 3. Contain

Choose the smallest action that stops the damage now.

| What happened | First action | What it costs |
| --- | --- | --- |
| Somebody uses the account of a person | End the sessions of the person and ask for a new password | The person enters again |
| The key of the feed is known to others | Take the key out of `STOCKGATE_FEED_KEYS` and start the portal again | The accounting system waits for the new key |
| The key of the carrier is known to others | Take the key out of `STOCKGATE_CARRIER_KEYS` and start the portal again | Deliveries are updated by phone |
| Data of other people can be read | Stop the page, or the portal if you are not sure | The suppliers do not see their orders |
| Nobody knows how they entered | Stop the portal | The same |

## 4. Find out what was reached

Start with `python -m app.alerts data/events/*.jsonl` (in PowerShell, write the names of the files). Then follow one person and one address through the days. Write what is proven, what is probable and what the log cannot say.

The log records logins, changes of an account and refusals. It does **not** record each order that somebody was allowed to read.

## 5. Tell who has to know

The contact asks the lawyer on the first day: personal data can have a legal deadline, and it counts from when you know. Say what happened, which data, what you did and what the person should do. Do not wait for the complete story, and do not guess.

## 6. Return, and learn

Return only with the cause fixed and a test that fails without the fix. Watch the alerts more often for a week. In five working days, write the report: times, cause, what helped, what delayed, and actions with an owner and a date. It names systems and decisions, never a guilty person.

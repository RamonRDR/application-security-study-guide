# M08: Answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Tools That Read Code

1. The four are false alarms, and each one has its reason:

| Function | Joined text | Who writes it |
|---|---|---|
| `find` | `self.rule` | One of two fixed sentences, chosen by the role |
| `search` | `self.rule` and `SORTS[sort]` | The visitor chooses a key, and the SQL of the key is in the code |
| `_change` | `new`, `self.rule`, `condition` | The two functions that call it, with fixed texts |
| `record_delivery` | `marks` | Only question marks, as many as the states |

The values of the visitor always go as parameters. Stage 1.0 has the same four comments and this reason in the docstring. After them, Bandit finds nothing in `app`.

2. Only the second line. The rule B105 looks for names such as `password`, `secret` and `token`, and `FEED_KEY` is not one of them:

```text
>> Issue: [B105:hardcoded_password_string] Possible hardcoded password: 'practice-feed-key'
   Severity: Low   Confidence: Medium
   Location: ./try_names.py:2:13
```

The value is the same and so is the danger. The tool read the name.

3. Bandit reports nothing, and the SQL injection of M02 is back. The comment said "a person checked this line", but the line changed after that. Treat a change in a line with `nosec` as a new line, and review it from the beginning. What really protects you is the test of M02, which attacks the search and fails with this change. A good answer sees the injection, says that the old decision does not cover the new code, and names a protection that runs the code. Delete the copy.

[Back to the lesson](../tools-that-read-code/README.md)

## Packages You Depend On

1. An example:

| Flaw | What it needs | Reach in the portal |
|---|---|---|
| CVE-2026-53539, a form full of `;` takes seconds | Any form sent by a visitor | Yes, and without a login: `/login` is a form. Our limit of 5 MB does not help, because 1 MB is enough |
| CVE-2026-53538, `;` separates fields | Another system in front that checks the form in a different way | Not today: nothing is in front of the portal |
| CVE-2026-53540, a negative size | Code that calls `parse_form` directly | No: the portal does not, and the description says that Starlette and FastAPI do not either |
| [CVE-2025-27516](https://github.com/advisories/GHSA-cpwx-vrp4-4pq7), a template leaves the sandbox | A visitor who writes the template | No: since M02 the greeting is a text, and the templates are files of ours. In the prototype, the answer would be yes |

The most dangerous result, running code, belongs to the last line, and still it is not the first to fix. The reach decided.

2. First `python-multipart`, today: one update to 0.0.31 or newer closes the three, and one of them stops the portal without a login. Then `jinja2` to 3.1.6, this week: it has no reach now, but the update is small, and someone may use a sandbox again. Before each one, read the list of changes. Change one package, calculate the hashes again, run the tests and the checker, and audit again. A good answer uses reach first, separates the two updates and has a test after each one.

3. pip refuses it (shortened):

```text
ERROR: THESE PACKAGES DO NOT MATCH THE HASHES FROM THE REQUIREMENTS FILE.
        Expected sha256 63cf8bbe7522de3bf65932fda1d9c2772064ffb3dae62d55932da54b31cb6c87
             Got        63cf8bbe7522de3bf65932fda1d9c2772064ffb3dae62d55932da54b31cb6c86
```

It answers only the first question: this is not the file that we tested. Here you changed the list, and in a real case someone could have changed the file. It says nothing about flaws. Delete `changed.txt`, and keep `old-versions.txt` for the next lesson.

[Back to the lesson](../packages-you-depend-on/README.md)

## A List of Components

1. The answers of the program, with the versions of this guide:

```text
sbom-1.0.json: starlette 1.11.2, OLDER than 1.11.10
sbom-1.0.json: typing_extensions 4.16.0, not older than 4.9
sbom-1.0.json: h11 0.16.0, not older than 0.16.0
```

As texts, the first two would be wrong: "1.11.2" comes after "1.11.10", because 2 comes after 1, and "4.16.0" comes before "4.9". The first mistake is the dangerous one, because it says that you are safe. In the third, "before 0.16.0" does not include 0.16.0.

2. It answers `sqlite is not in the list`. That means "I do not know", and not "you do not have it": SQLite came with Python, and not from `runtime.txt`. Ask Python on the machine where the portal runs. On ours it was 3.45.1:

```bash
python -c "import sqlite3; print(sqlite3.sqlite_version)"
```

3. An example: "The portal in use today does not have this flaw. One old version has the package with the flaw, and we are checking if anyone still uses it. The flaw only matters where visitors can write page templates, and the portal has not allowed that since stage 0.2. I will confirm on Monday at 10:00." A good answer starts with the conclusion, separates the versions, says what is still not known, and has a time for the next news.

[Back to the lesson](../a-list-of-components/README.md)

## Security Checks in the Pipeline

1. An example:

- (a) Stops. It depends on the change, and a page without a rule is always a real problem.
- (b) Stops. The author can take the key out before others copy it, and has to change the key too. If it gives many false alarms, adjust the rule first.
- (c) Stays out. A number does not say what to do, and people learn to improve the number.
- (d) Stops. A different file is never a detail.
- (e) Informs, once a night, only against your own test copy. It is too slow for each change. The person on duty that week reads it in the morning.
- (f) Informs, or is turned off with a written reason. If it blocks, people write `nosec` without reading, also on the tenth warning, which was right.

2. Today, read the findings and decide each one, as in [Packages You Depend On](../packages-you-depend-on/README.md): update what has reach, and for what waits, use `--ignore-vuln` with the ID, and write beside it the reason, the owner and a date to look again. Now the job is green, and the next red means something new. After today, one person per week receives the result, with a deadline of, for example, two working days.

Making it required would stop changes that have nothing to do with the package, and someone would turn it off on the first urgent day. Deleting it hides the problem. A good answer empties the list first, gives the result to one person and keeps the exception with a date.

[Back to the lesson](../security-checks-in-the-pipeline/README.md)

## Events Worth an Alert

1. An example:

| Case | Decision | First action |
|---|---|---|
| (a) | Event | |
| (b) | Event, and a letter to Ana would be good | |
| (c) | No record: it happens all day in every machine | |
| (d) | Event and alert | Ask the carrier if its key changed |
| (e) | Event, to answer "who approved this?" | |
| (f) | Event and alert | Call Bruno, and end the sessions |

2. Five events `login_refused`, one `login_blocked` and `0 alert(s)`. Nobody entered, and the limit of M03 did its work, so nobody has to wake up. Two opinions are defensible: this is right, or a blocked login should warn Bruno by a letter. What is not a good answer is an alert for every blocked login: people forget passwords every Monday.

3. For example: "one address was refused for 5 or more different people in one day". The attacker of 11 minutes appears after about an hour. It also accuses an office where many employees share one address, on the day after a holiday. A total per day for one name also works, and accuses the person who forgot the password. A good answer changes the window or the key of the count, names a false alarm and says what the reader checks to tell one from the other, for example if a login of that address was accepted before.

[Back to the lesson](../events-worth-an-alert/README.md)

## Receiving a Report

1. In stage 0.3, Ana sees "Vale Verde: Wooden pallets, 48000 cents, approved". The report is right. It is the flaw `order-of-another-company`, closed in 0.4. In `my-stockgate`, the answer is 404, and the log has an event `request_refused` with the order 3.

2. An example of the first answer: "Hello, Elisa. Thank you for writing, and for stopping at the first order. Your report has the number 12. A person is checking it now, and you will have news from us by Tuesday. Please do not try other orders and do not keep the price that you saw. Is this the best address to reach you?"

And of the third: "We repeated what you described. We consider it serious, because any supplier could read the prices of another with only a login. The fix is ready in version 0.4, and we will install it tomorrow night. We are also checking if someone used it before. When it is in use, we will write again. Do you want your name in our thanks?"

A good pair of answers thanks, has a number and a date, gives the reason of the severity, and does not blame Elisa for having seen the order. It also does not tell what the logs will show: version 0.3 has no event of this, so Nortefrio may never know who else looked.

3. It is not a flaw. The header is deprecated and could create flaws in old browsers, and the report shows nothing that an attacker could do. An example: "Thank you for the report. We do not send `X-XSS-Protection` on purpose, because it is deprecated, and without it nobody gains anything. We are closing this case. If you have steps that show a script running in the portal, send them, and we will open it again at once. We do not pay for reports. Our page says what we offer."

Do not add "our pages are safe against scripts". In version 0.3 it is false: the comments run scripts until 0.5. A good answer explains why this header changes nothing, leaves the door open for real steps, answers about the money without anger and promises nothing that you did not check.

[Back to the lesson](../receiving-a-report/README.md)

## Responding to an Incident

1. The list of times:

| Hour (UTC) | What happened | Source |
|---|---|---|
| 02:11:04 to 02:16:39 | 203.0.113.50 receives 12 refusals, for six people and for names that do not exist | Log |
| 02:17:12 | It enters as Bruno | Log |
| 02:18:30 to 02:19:31 | It asks for six orders that are not of Vale Verde, and is refused | Log |
| 02:20:15 | The page of the staff is refused | Log |
| 02:24:40 | It turns on a second factor in the account | Log |
| 08:29:14 to 08:32:10 | Bruno, from the usual address, is refused five times and then blocked | Log |
| 08:40 | Bruno calls Carla | Carla |
| 09:14:26 | Carla approves order 23 for 5100 | Log |
| 09:20 | Someone opens the log for the first time | You |

Three alerts are one incident: the address, the login of Bruno and the orders. Elena is a false alarm: the four refusals and the login came from 192.0.2.77, the same address of the login of the day before, and the strange address has only one refusal with this name. It is strong evidence and not proof, so ask Elena anyway. It takes one call.

2. First copy `data/events` and the database, as the plan shows. Then close the account in one transaction: the sessions, the codes of reset, the password and the second factor.

```sql
BEGIN IMMEDIATE;
DELETE FROM sessions WHERE person = (SELECT id FROM people WHERE name = 'bruno');
DELETE FROM reset_codes WHERE person = (SELECT id FROM people WHERE name = 'bruno');
UPDATE people SET password = 'scrypt$14$8$5$00$00', second_factor = NULL, new_second_factor = NULL
    WHERE name = 'bruno';
COMMIT;
```

The new value has the form of a hash, and no password gives it. If you only end the sessions, the attacker enters again with the same password. And the second factor is theirs: it is what keeps the real Bruno outside, also after a new password. We tried these commands in a copy of the data: the old session and the right password were refused. Then hold the payment of order 23, and call Bruno on a number of the contract. The rest of the portal can stay open, because the refusals show that the limits between companies worked.

3. An example:

- **Proven:** that address entered as Bruno, was refused in six orders and in the page of the staff, and turned on a second factor. The price of order 23 changed between the backup and the approval.
- **Probable:** the attacker guessed the password, because it worked at the fifth try for this name. The attacker changed the price. The attacker read the orders 34 and 37, because the numbers jump from 33 to 35 and from 36 to 38, and an allowed order leaves no event.
- **What the log cannot say:** who the person is, which orders, documents and comments of Vale Verde were read, who changed the price, and if the phone in the profile was changed. `approve` calls `record`, and `change_price` and `change_profile` do not, neither in stage 1.0.

4. An example of the report. The names of the owners are roles, and the dates are of the invented case.

**Summary.** On June 11, from 02:17 until the containment at 09:25, someone used the account of a supplier, Vale Verde. The data of this company could be read. The price of one order was changed, and the approval happened before we noticed. The payment was stopped. We found no access to the orders of other companies, and the tries that the log shows were refused.

**Times.** The table of item 1.

**Cause.** The portal accepted a password that could be found in five tries, and a password alone was enough to enter. The limit of tries is for each name and address, so one address could try many people.

**What helped.** The refusals had name, address and order. The rules between companies held. Bruno called soon.

**What delayed.** The alert could be read at 02:17, and nobody ran it until 09:20. After the call, 40 minutes passed, because there was no rule to open the log when a supplier cannot enter. The change of a price leaves no event.

| Action | Owner | Date |
|---|---|---|
| Run the alerts every 10 minutes and call the person on duty | Operations | June 15 |
| Record the change of a price and of a profile, with a test | Development | June 17 |
| Limit the refusals of one address for all the names together | Development | June 24 |
| Ask every supplier to turn on the second factor | Contact | June 30 |

A good report can be checked, hour by hour. It says what is not known, has a cause in the system and not in a person, and each action would have prevented or shortened this incident. "Be more careful" is not an action.

5. The checker attacks the 22 flaws and uses the portal:

```text
22 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

The differences to stage 1.0 should be small: the number of the version, comments, and what you did in your own way. Look back at the list. The 22 flaws had only five causes:

| Cause | Flaws | Where |
|---|---|---|
| Data became code | 3 | SQL, template, script in a comment |
| Nobody asked "may this person do this now?" | 6 | Orders, staff page, role, price, forms and frames of another site |
| What opens a door could be guessed, copied or kept | 7 | Passwords, sessions, cookie, reset code, hash, key |
| Something from outside was used without a check | 4 | Name and content of a file, address, notice |
| The wrong people knew, or nobody did | 2 | Error with details, attack without a trace |

These are the flaws that the guide planted. The checker knows them and no others, so its zero does not say that your portal is safe. In the next system, start from the five causes, and not from the list.

[Back to the lesson](../responding-to-an-incident/README.md)

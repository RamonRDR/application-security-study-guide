# Responding to an Incident

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Contain an incident, keep the evidence and write a report without blame

## Prerequisites

[Receiving a Report](../receiving-a-report/README.md), and `app/alerts.py` from [Events Worth an Alert](../events-worth-an-alert/README.md).

## Concepts

An alert says that someone entered as Bruno. Your first impulse is to fix: change the password, restart the portal, delete the strange files. Each of these also destroys what would tell you how they entered. In an incident, the order of the actions matters more than the speed of each one:

1. **Decide who leads.** One person decides and writes the times, and does not repair.
2. **Keep the evidence.** Copy the log and the database before you change them, and save the hash of each copy. It takes a minute.
3. **Contain.** Choose the smallest action that stops the damage now. If the damage continues while you copy, contain first and write down that you did.
4. **Find out what was reached.** Separate what is proven, what is probable and what the log cannot say.
5. **Tell who has to know.** With personal data there can be a legal deadline. In the [GDPR](https://gdpr-info.eu/art-33-gdpr/), it is 72 hours after you become aware. The lawyer decides, from the first day.
6. **Return and learn.** Close the cause, and write a report without blame.

Without blame is not kindness only. If the report says "Bruno chose a weak password", the next person hides a mistake. If it says "the portal accepted a password that could be guessed, and nobody read the alert until 9:20", there are two things to fix.

## Examples

Copy the plan of the stage to your project, and read it now, on a calm day. Copy also the folder of an invented incident:

```bash
cp -r ../application-security-study-guide/stockgate/1.0/docs docs
cp -r ../application-security-study-guide/practice/m08/responding-to-an-incident incident
```

The story: on June 11, 2026, at 8:40, Bruno calls Carla, because the portal refuses the password. At 9:20 you open the logs of the two last days, in the format of `app/events.py`. The hours are in UTC, and the people and addresses are invented. First the hashes, then the alerts, and then one address through the day:

```bash
python -c "import hashlib, sys; [print(hashlib.sha256(open(n, 'rb').read()).hexdigest(), n) for n in sys.argv[1:]]" incident/events/2026-06-10.jsonl incident/events/2026-06-11.jsonl
python -m app.alerts incident/events/2026-06-10.jsonl
python -m app.alerts incident/events/2026-06-11.jsonl
python incident/follow.py from 203.0.113.50 incident/events/2026-06-11.jsonl
```

## Expected results

June 10 has no alert. June 11 has four:

```text
ALERT: 203.0.113.50 tries the logins of 7 people. Check if any login of this address was accepted
ALERT: bruno entered after 4 refused logins. Ask bruno by another channel, and end the sessions
ALERT: elena entered after 4 refused logins. Ask elena by another channel, and end the sessions
ALERT: bruno asks for orders that are not theirs. Look at what this session did today
4 alert(s)
```

The address has 21 events. These are some of them:

```text
2026-06-11T02:11:04  login_refused     ana  203.0.113.50  address=POST /login  status=401
2026-06-11T02:16:39  login_refused     bruno  203.0.113.50  address=POST /login  status=401
2026-06-11T02:17:12  login_accepted    bruno  203.0.113.50
2026-06-11T02:18:30  request_refused   bruno  203.0.113.50  address=GET /orders/{order_id}  status=404  order=31
2026-06-11T02:19:31  request_refused   bruno  203.0.113.50  address=GET /orders/{order_id}  status=404  order=38
2026-06-11T02:20:15  request_refused   bruno  203.0.113.50  address=GET /staff/people  status=403
2026-06-11T02:24:40  second_factor_on  bruno  203.0.113.50
```

You already have the first hour, the last one and a direction to look. `follow.py` accepts any field: use `who bruno` or `who elena` in the same way.

## Common errors

Ending the sessions and believing that it is over, when the attacker knows the password. Writing "nothing else was accessed", when the truth is "the log does not show it". Following only the alerts and not the hours around them. Calling the number in the profile of an account that the attacker controls: use a number that you had before. Mixing hours of two time zones in one list. Discussing whose fault it is while the session is still open.

## Safety

Do not attack back, and do not scan the address of the attacker: it may belong to another victim, and you do not have permission. Work on copies. They have personal data, so give them to few people and delete them when the case ends. In a real incident, call for help early.

## Guided activity

1. Write the list of times, from the first strange event to 9:20. Then decide which of the four alerts belong to the incident, and which one is a false alarm. What is your evidence?
2. It is 9:25. Choose the containment and its order. What stays open if you only end the sessions of Bruno? Look at the last event of the address.
3. Two new facts. Order 23 belongs to Vale Verde, and Carla approved it at 9:14 for 5100. The backup of 23:00 of the day before says 4100, and Bruno did not change it. Read which functions of your `app/orders.py` and `app/people.py` call `record`. Then write three lists: proven, probable, and what the log cannot say.
4. Write the report in one page: summary, times, cause, what helped, what delayed, and actions with an owner and a date. Read it as if you were Bruno.
5. Check your portal one last time, with every flaw of the guide, and compare it with stage 1.0:

```bash
python ../application-security-study-guide/practice/check.py M02 M03 M04 M05 M06 M07 M08
```

Compare with the [answer](../answers/README.md#responding-to-an-incident).

## Summary

Lead, keep, contain, find out, tell, return. Write each hour, and separate what you know from what you suppose. The report names systems and decisions, never a guilty person. With this, the module closes, and the portal has no planted flaw open. That is not the same as a safe portal: it is a portal where many attacks leave a trace, and where someone knows what to do.

## Navigation

[Guide](../../../README.md) · [Previous: Receiving a Report](../receiving-a-report/README.md)

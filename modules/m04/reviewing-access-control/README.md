# Reviewing Access Control

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Review the permissions of a service and report each finding with its evidence

## Prerequisites

[Testing Every Role](../testing-every-role/README.md).

## Concepts

Until now you had a list of flaws and a checker. In a review you have neither. Another team gives you a service and asks: "are the permissions right?". Reading the code from the first line to the last does not work well, because the eye believes what it reads. Start from the rules, and look for the place where each one is enforced:

1. **Rules.** Write who may do what, in the words of the business. If nobody can tell you, that is the first finding.
2. **Addresses.** List all of them, from the code and not from the screens.
3. **Questions.** For each address: which role, whose record, which fields, in which state? And where does each answer come from, the login or the visitor?
4. **Proof.** Send the request. A suspicion without a proof goes into the report as a question.

Each finding has four parts: the place, the proof that anyone can repeat, the impact on real people, and the fix. Also write what you checked and found right. "I found nothing here" is useful when it says what you tried. "The service is secure" is not, because no review can prove it.

## Examples

The service of this lesson controls the reservations of the unloading docks of Nortefrio. It is one small file and does not open the network. Copy its folder, in the folder that contains `application-security-study-guide`:

```bash
cp -r application-security-study-guide/practice/m04/reviewing-access-control my-review
cd my-review
python service.py rosa GET "/bookings/1"
python service.py rosa GET "/bookings/3"
python service.py noa GET "/bookings"
```

The rules are in the first lines of `service.py`. Rosa and Davi are drivers of two carriers, Mara is a planner, and Noa is a trainee, who may do nothing yet. Each command is one request, and the data starts again every time. Look at the function behind the third command:

```python
def list_bookings(person, form):
    found = BOOKINGS.values()
    if person["role"] == "driver":
        found = [booking for booking in found if booking["carrier"] == person["carrier"]]
    return 200, list(found)
```

## Expected results

```text
200 [{"carrier": "Rota Sul", "hour": 9, "cargo": "Frozen fish", "state": "booked"}]
404 "No such booking"
200 [{"carrier": "Rota Sul", "hour": 9, "cargo": "Frozen fish", "state": "booked"}, {"carrier": "Rota Sul", "hour": 7, "cargo": "Ice", "state": "arrived"}, {"carrier": "Via Norte", "hour": 11, "cargo": "Vaccines", "state": "booked"}]
```

The first two answers are right. The third is a finding, and this is how to report it:

| Part | Finding 1 |
|---|---|
| Place | `list_bookings`, address `GET /bookings` |
| Proof | `python service.py noa GET "/bookings"` shows the three bookings. The rule says that a trainee may do nothing |
| Impact | Any role that is not `driver`, also one created next year, reads the cargo and the hours of every carrier |
| Fix | Ask `may_reach` for each booking, whatever the role is. An unknown role then receives an empty list |

## Common errors

Reporting everything that looks strange: `opening_hours` has no check, and the rule says that it is public. Writing "broken access control" as the title: the team does not know what to change. Stopping at the first finding of a function. Trusting a good name, such as `may_reach`, without looking at who calls it, and with what.

## Safety

A report of open flaws is itself a secret until they are closed. Send it only to those who will fix them, by a private channel, and use invented data in the proof. Do not send a proof that deletes something in a system in use: say how to see it in a copy.

## Guided activity

1. Review the rest of `service.py`. Write a finding with the four parts for each problem that you can prove, and put them in order: what should the team fix first? A field goes at the end of the command, as in `carrier="Rota Sul" hour=15`. Do not open `fixed.py` yet.
2. Write the section "What I checked and found right", for at least two addresses, with the requests that you tried.
3. Repair your `service.py`, and repeat each proof. Then run a normal use of each role: does everyone still do their work?

Compare with the [answer](../answers/README.md#reviewing-access-control).

## Summary

Review from the rules to the code: list the addresses, ask the same questions of each one, and prove what you find with the smallest request. Report the place, the proof, the impact and the fix, and say also what you checked and found right.

## Navigation

[Guide](../../../README.md) · [Previous: Testing Every Role](../testing-every-role/README.md)

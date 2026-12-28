# What Application Security Is

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Tell a flaw, a threat and a risk apart with one example of each

## Prerequisites

Reading simple Python and knowing what a request and a database are. Nothing needs to be installed for this lesson.

## Concepts

A normal test asks: "does the program do what it should?". Application security asks a second question: "what else does it do, when someone wants it to?". The person on the other side may be curious, dishonest or only distracted, and sends requests that no form of yours would send.

Three words are often mixed up. Keep them apart, because each one asks for a different answer:

| Word | What it is | Question |
|---|---|---|
| Flaw | A weak point of the system: something it allows and should not | What do we fix? |
| Threat | Something bad that someone could do or cause | What are we afraid of? |
| Risk | How likely the threat is, together with how much it would hurt | What do we fix first? |

A flaw is in your code or settings, so you can remove it. A threat is in the world: the dishonest supplier exists even if your code is perfect. The risk depends on both, and on what the system keeps. The same flaw is small in a list of public holidays and serious in a list of salaries.

There is no "secure" as a final state. What you can say honestly is which attacks you tried, on which version, and that they stopped working.

## Examples

A portal has a page with the phone of every person. Only the staff has the link in the menu. This is the code of the page, shortened:

```python
@router.get("/staff/people")
def staff_people(db, person):
    return db.execute("SELECT name, company, phone FROM people").fetchall()
```

Read it and answer before you go on: what is the flaw, what is a threat and what decides the risk?

## Expected results

- **Flaw:** the function receives `person` and never checks who that is. Any person with a login gets the list. The menu only hides the address.
- **Threat:** a supplier types the address and copies the phones of the competitors.
- **Risk:** the attack is easy, because an address is enough. The damage depends on the data: here, personal data of partners. Easy and harmful together put it near the top of the list.

This flaw is real. It is planted in the project of this guide, and you will prove it and fix it before the end of this module.

## Common errors

"We are too small to be attacked": many attacks are automatic and do not choose by size. "The page has no link, so nobody finds it": an address can be guessed, shared or read in the history of a browser. "We use a famous framework": it helps, but it does not know that a supplier may not see the phones of the others. That rule is yours.

## Safety

This guide shows attacks only to prove that a flaw is real and that its fix works. Everything happens on your own machine, against a portal made for it. The next lesson explains why this limit is not a detail.

## Guided activity

Say if each sentence describes a flaw, a threat or a risk. One of them mixes two: split it.

1. A former employee wants to delete the orders of the company.
2. The login accepts any number of wrong passwords.
3. It is likely that someone will change a price after the approval, and each case would cost thousands.
4. The error page shows the SQL query, and a visitor could use it to prepare an attack.

Then think of a program that you wrote or use, and write one flaw, one threat and one risk of it. Compare with the [answer](../answers/README.md#what-application-security-is).

## Summary

A flaw is what the system allows and should not. A threat is what someone could do with it. The risk joins chance and damage, and gives the order of the work. Security is never finished: say what you tested and what stopped.

## Navigation

[Guide](../../../README.md) · [Next: Permission and Limits](../permission-and-limits/README.md)

# What Is Worth Protecting

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

List what the portal protects and what each loss would cost

## Prerequisites

[Prove, Fix and Check](../../m00/prove-fix-and-check/README.md), with your folder `my-stockgate`.

## Concepts

In M00 you had a list of flaws. A real system comes without one. Before you look for flaws, you need to know what would hurt, who would try and where they would enter. This work is called threat modeling, and it answers [four questions](https://github.com/adamshostack/4QuestionFrame/blob/main/README.md) proposed by Adam Shostack: what are we working on, what can go wrong, what are we going to do about it, and did we do a good job?

You will write the answers in one file, `threat-model.md`, with one section for each lesson. The portal does not change in this module. **Keep `flaws.json` and `attacks.py` closed until the last lesson**, where you will compare. The code still has the marks `PLANTED FLAW`. When you meet one, do not copy it: write what the portal does, in your own words.

Start with the assets. An asset is something that the company, or a person, would miss. It can be data, but also a function that has to work or a belief that has to be true, such as "an approved price was really approved". For each asset, ask about three losses:

- **Read:** what happens if the wrong person reads it? This is a loss of confidentiality.
- **Change:** what happens if the wrong person changes it? This is a loss of integrity.
- **Stop:** what happens if it disappears or does not answer? This is a loss of availability.

Write who is hurt and how. "It would be bad" does not help anyone to choose. And do not invent an amount of money that nobody measured.

## Examples

A good place to start is what the system stores. Run the portal once, so that the folder `data` exists, and ask the database for its tables:

```bash
python -m sqlite3 data/stockgate.db "SELECT name FROM sqlite_master WHERE type = 'table'"
python -m sqlite3 data/stockgate.db "SELECT * FROM orders"
```

## Expected results

With new data, the answer is:

```text
('people',)
('sessions',)
('reset_codes',)
('mail',)
('orders',)
('comments',)
(1, 'Serra Azul', 'Paper boxes', 12000, 'approved')
(2, 'Serra Azul', 'Packing tape', 3500, 'open')
(3, 'Vale Verde', 'Wooden pallets', 48000, 'approved')
(4, 'Vale Verde', 'Labels', 1900, 'open')
```

One row of `orders` already holds two assets, because the price and the approval are lost in different ways:

| Asset | If the wrong person reads it | If the wrong person changes it | If it stops |
|---|---|---|---|
| Prices of each company | A competitor offers a little less and wins the next order | Nortefrio pays a wrong amount | People ask for prices by phone. Slow, but possible |
| Approval of an order | Little: the supplier already knows it | Something that nobody approved is bought | New orders wait |

The worst column is not the same in the two lines. That is the reason for asking three times.

## Common errors

Listing technology: "the server" and "the database" are places, and what matters is what they hold. Listing only data: a portal that is closed on the day of the deliveries also hurts. Writing "high" in every cell: then the table chooses nothing. Forgetting people: the phone belongs to Ana, not to Nortefrio.

## Safety

A threat model says where a system is weak. For a real system, keep it where only the team can read it, and never put real data in the examples. Yours is about a fictional portal, so you may show it to anyone.

## Guided activity

1. Create `my-stockgate/threat-model.md` with this start, and copy the table with its two lines:

```markdown
# Threat model of Stockgate

Version of the portal: 0.1, with two fixes

## Assets
```

2. Use the portal as `ana` and as `carla`, open every page and look at the other tables. Add at least four assets, with the three losses of each. One of them must not be in a table of the database.
3. Mark the worst cell of each line in bold. Then choose the one asset that you would protect first, and write why in one sentence.

Compare with the [answer](../answers/README.md#what-is-worth-protecting).

## Summary

An asset is what someone would miss: data, a function or something that must be true. Ask what is lost when the wrong person reads it, changes it or stops it, and say who is hurt. The worst answer tells you what kind of protection the asset needs.

## Navigation

[Guide](../../../README.md) · [Next: Who Would Attack](../who-would-attack/README.md)

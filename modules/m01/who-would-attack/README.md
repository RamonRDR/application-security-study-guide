# Who Would Attack

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Describe possible attackers by what they want and what they can already do

## Prerequisites

[What Is Worth Protecting](../what-is-worth-protecting/README.md), with the section "Assets" in `threat-model.md`.

## Concepts

"A hacker" is not a useful answer to "who would attack?". It does not say what the person wants, or from where they start, so any defense looks good. Describe each attacker with three facts:

1. **What they want.** Usually it is one of your assets, or money, or a machine to use for something else.
2. **What they can already do.** A login, a key, knowledge of the system, a place in the same network.
3. **What would make them give up.** Time, cost or the chance of being discovered.

The second fact changes the most. A better login stops a stranger and does nothing against a supplier who already has one. For that person, the door is open by design, and the defense has to be inside.

Write down the limits too. A small company does not plan its portal against the secret service of a country, and saying so is part of the model.

## Examples

Two attackers of Stockgate:

| Attacker | Wants | Can already do | Gives up when |
|---|---|---|---|
| A supplier who competes | The prices of the other company, and a better place for its own orders | Log in, and send any address and any field, not only what the page shows | Being discovered would cost the contract |
| A stranger with an automatic tool | Any account or any machine. Never heard of Nortefrio | Reach the pages without a login, thousands of times, with lists of common passwords | The next target is easier |

Decide before you read on: the portal keeps no record that joins a person to the orders that this person opened. Which of the two does this help more?

## Expected results

It helps the supplier. The last column says that this person fears being discovered, and without a record there is nothing to fear. The stranger does not care, because nobody knows who that is, with or without a record. What bothers the stranger is a limit on the number of tries.

So the description already points to two different defenses, before anyone read a line of code.

## Common errors

Describing a real person, such as "Bruno is dishonest": describe a position, "a supplier who competes", because the next one will have another name. Counting only outsiders: many losses begin with a login that is valid. Giving an attacker every power: then no defense makes sense. Forgetting mistakes: a tired employee who sends the wrong file wants nothing, and the loss is the same.

## Safety

Modeling an insider is not an accusation. In a real team, write positions and never names, and explain it before you show the table. Do not investigate or test a colleague: that needs the permission that you studied in [Permission and Limits](../../m00/permission-and-limits/README.md), and more people than you.

## Guided activity

1. Add the section `## Attackers` with the two lines above and three more: a former employee, a curious employee, and a partner whose system was invaded (the carrier or the accounting system). To fill "can already do", look at what `carla` sees and read `app/partners.py`.
2. A colleague proposes only one improvement for the next month: a second step in the login, with a code from the phone. For each of the five, say if it helps, and why.
3. Write one attacker that this model will not consider, with the reason.

Compare with the [answer](../answers/README.md#who-would-attack).

## Summary

Describe an attacker by what they want, what they can already do and what makes them give up. Who is already inside needs other defenses than who is outside. Write down also whom you decided not to consider.

## Navigation

[Guide](../../../README.md) · [Previous: What Is Worth Protecting](../what-is-worth-protecting/README.md) · [Next: Drawing the Data Flow](../drawing-the-data-flow/README.md)

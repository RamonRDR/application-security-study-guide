# Permission and Limits

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Decide what you may test, with whose permission and where to stop

## Prerequisites

[What Application Security Is](../what-is-application-security/README.md).

## Concepts

Testing the security of a system is the same action as attacking it. What makes the difference is permission. In many countries, entering a system without it can be a crime, even when nothing was damaged and even when the intention was to help. This lesson is not legal advice: the law changes from place to place, and a real doubt is a question for a lawyer.

A permission that you can use answers five questions, in writing:

1. **Who** gives it? Only the owner of the system can. Your manager may not own the server of a supplier.
2. **What** may be tested? Addresses, accounts and environments. What is not on the list is outside.
3. **How**? For example: no attempt to bring the service down, no message to real people.
4. **When** does it start and end?
5. **Whom** do you tell, and how, when you find something?

Some companies publish these answers for everyone, in a page called a vulnerability disclosure policy or in a reward program. Others publish a file called `security.txt`, which says how to contact them. The file alone is not a permission: [its standard](https://datatracker.ietf.org/doc/html/rfc9116) says so, in the section "No Implied Permission for Testing". Read the policy, and stay inside it.

Permission also has an end inside the test. Stop when you have proved the flaw. One order of another company proves that the door is open. The other ten thousand prove nothing more, and are data of real people in your hands.

## Examples

Ana buys in an online store. The address of her receipt ends with `/receipts/8120`. She wonders what happens with 8121.

| What Ana does | Inside the limit? |
|---|---|
| Opens her own receipt again | Yes. It is hers, and it is the normal use of the store |
| Changes the number to 8121 "only to see" | No. Nobody allowed the test, and the receipt belongs to another person |
| Tells the store what worries her, without testing | Yes. She describes the address and lets the owner check |
| Installs a copy of the same program on her machine and tests it | Yes, if the license of the program allows it. The copy is hers |

## Expected results

Notice that the second line is the smallest attack possible: one digit in an address, without any tool. The size of the action does not decide. Who owns the system, and what they allowed, does.

In this guide the five answers are ready. You are the owner, the target is Stockgate, the place is `127.0.0.1`, the time is now, and the person to tell is you.

## Common errors

"I meant well": the owner sees only an unknown person in the logs. "It is the site of my company": check who may authorize, and ask in writing. "It is hosted in the cloud, and I pay for it": the provider also has rules for tests. "I will ask for permission after I find something": then the test without permission already happened.

## Safety

If you already have in front of you something that you should not see, stop, do not copy it, do not share it and do not look for more. Write down the time and what you did, and tell the owner by the contact that they publish. Do not ask for money in exchange for the details.

## Guided activity

For each situation, answer: may you go on? If not, what is missing?

1. A friend says: "try to break into my new site". The site uses an online store service that your friend rents.
2. A company has a public policy that allows tests on `shop.example`. You found an interesting address on `mail.example`, of the same company.
3. You have a written permission for the test environment, until Friday. On Friday you proved that one supplier can read an order of another. It would be easy to write a loop that saves all of them, for the report.
4. You want to run the attacks of this guide against your own copy of Stockgate, on your machine.

Then write the permission that your friend of the first situation would need to give, with the five answers. Compare with the [answer](../answers/README.md#permission-and-limits).

## Summary

Permission comes from the owner, in writing, before the test, and says what, how, when and whom to tell. Without it, do not test: tell. With it, prove the flaw with the least possible and stop.

## Navigation

[Guide](../../../README.md) · [Previous: What Application Security Is](../what-is-application-security/README.md) · [Next: The Stockgate Portal](../the-stockgate-portal/README.md)

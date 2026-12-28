# Receiving a Report

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Publish how to report a flaw and answer the person who found one

## Prerequisites

[Events Worth an Alert](../events-worth-an-alert/README.md) and your folder `my-stockgate`.

## Concepts

A stranger finds a flaw in your portal and wants to help. They look for an address, find only the sales form, and nobody answers. After a month they publish it, or give up, and the flaw stays open. Many reports are lost because nobody said where to send them.

A page about reports needs four parts:

- **Where to write**, to a mailbox that more than one person reads.
- **What you promise**, in days that you can keep. A short promise that you break is worse than a longer one.
- **What is allowed**, which is the scope: own accounts, one proof, no data of other people, nothing that slows the portal.
- **Good faith.** Who follows the page will not be sued. This sentence needs the approval of the lawyer and of the management, because a developer cannot promise it alone.

For programs and researchers to find the page, there is a small text file, `security.txt`, defined in [RFC 9116](https://datatracker.ietf.org/doc/html/rfc9116). A site serves it by HTTPS at `/.well-known/security.txt`. `Contact` and `Expires` are required. The date exists because an old address is worse than none, and the RFC recommends less than a year. The file alone does not give permission to test: that is in the policy.

## Examples

Copy the page of the stage and read it. For each promise, ask who would keep it on a holiday:

```bash
cp ../application-security-study-guide/stockgate/1.0/SECURITY.md .
```

This is a `security.txt` that would go with it. It is only an example: the company is invented, the addresses do not exist, and the portal of the practice does not serve the file, because it is never published:

```text
Contact: mailto:security@nortefrio.example
Expires: 2027-06-30T23:59:00Z
Preferred-Languages: pt, es, en
Canonical: https://portal.nortefrio.example/.well-known/security.txt
Policy: https://portal.nortefrio.example/security-policy
```

When a report arrives, answer in this order:

1. **We received it.** Thank the person, give a number and the date of the next news. Do not discuss yet if it is true.
2. **We could repeat it, or not.** Repeat it in your own copy, never with the data of a real person. If it does not work, ask one precise question.
3. **How serious it is, and when we fix it.** Give the reason, with the impact and the ease of M01.
4. **It is fixed.** Ask if the person wants their name in the thanks, and agree on the date to publish.

When the flaw is in a product that other companies install, it may also receive a CVE, a public number that everyone uses to talk about the same flaw. You saw some in [Packages You Depend On](../packages-you-depend-on/README.md). A portal that only one company runs usually does not need one.

## Expected results

You have a page with an address, promises, a scope and good faith, and an order of four answers. The person who reports knows, on every day, what happens next. This is what makes them wait before publishing.

## Common errors

Answering first with the lawyer: a threat ends this report and all the next ones. Asking for a video, a form of three pages or a number of severity before you read. Saying "it is not a flaw" because the text is rude or badly written. Fixing in silence, so the person discovers it alone. Promising money that nobody approved. Forgetting the date of `Expires`: put its renewal in the calendar of the team.

## Safety

A report can bring a file or a link that attacks who opens it. Read the text first, and do not run a program that came with it: write the steps again yourself. If the report has data of other people, limit who sees it and delete it when the case ends. And when you are the one who finds a flaw, the rules of [Permission and Limits](../../m00/permission-and-limits/README.md) are for you.

## Guided activity

Two invented reports arrived today. In this story, Nortefrio still uses version 0.3.

```text
REPORT 1
Hello. I work for Serra Azul and use the portal every week (/health says 0.3.0).
I typed /orders/3 in the address instead of /orders/1 and I saw an order of Vale Verde,
with its price. I stopped there and I did not open other numbers.
I have not told anyone. Elisa
```

```text
REPORT 2 - CRITICAL!!! CVSS 9.8
Your site is VULNERABLE. The header X-XSS-Protection is missing in /login, hackers can
take everything. I will publish in 24 hours. Send the payment for my work today.
```

1. Repeat report 1 in a copy of stage 0.3. Stop your portal, and in the folder that has `my-stockgate` and the clone, with the environment of the portal active, run the commands below. Log in as Ana, open `/orders/3`, stop it and delete the folder `reported`. Then try the same in `my-stockgate`.
2. Write the first and the third answer to Elisa.
3. Decide if report 2 is a flaw. You saw this header in [Headers with a Reason](../../m05/headers-with-a-reason/README.md). Write one answer that closes the case with respect.

```bash
cp -r application-security-study-guide/stockgate/0.3 reported
cd reported
python -m app
```

Compare with the [answer](../answers/README.md#receiving-a-report).

## Summary

Say where to write, what you promise, what is allowed and that good faith is safe. Answer in order: received, repeated, serious or not and when, fixed. Judge the flaw, and not the tone of who writes. A clear answer today brings you the next report.

## Navigation

[Guide](../../../README.md) · [Previous: Events Worth an Alert](../events-worth-an-alert/README.md) · [Next: Responding to an Incident](../responding-to-an-incident/README.md)

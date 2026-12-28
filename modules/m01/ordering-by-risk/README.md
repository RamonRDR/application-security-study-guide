# Ordering by Risk

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Order threats by impact and ease of attack, with the reason in writing

## Prerequisites

[Finding Threats with STRIDE](../finding-threats-with-stride/README.md), with your list of threats. The tables use the numbers T1 to T12 of its answer. As optional depth: [choosing tests by risk](https://github.com/RamonRDR/software-testing-study-guide/blob/v1.0.0/modules/m08/risk-based-strategy/README.md).

## Concepts

You have twelve threats and one week. Something has to wait, and if nobody chooses, the loudest person does. Give each threat two levels, high, medium or low, and write the reason next to each one.

- **Impact.** Look at your table of assets: which cell is lost, for how many companies, and can it be undone? A portal that stopped can start again. A price that a competitor read is not a secret anymore.
- **Ease.** Look at your table of attackers: what do they need that they do not have yet? Count facts: a login, a special tool, a secret, the help of another person, luck.

The reason is worth more than the level. "High" cannot be discussed. "High, because it needs only a login and one extra field" can be checked, and corrected by someone who knows more. For the same reason, do not multiply points until you get a number with decimals: it looks measured, and it is still your opinion.

Then choose one of [four decisions](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) for each threat:

| Decision | What it means | Its cost |
|---|---|---|
| Reduce | Make it harder or less harmful, with a change in the system | Work now, and care later |
| Avoid | Remove the function that brings the threat | Someone loses the function |
| Transfer | Give the task to another company, with a contract | You still answer to your customers |
| Accept | Do nothing, on purpose | It may happen. Someone signs, and there is a date to look again |

Accepting is a decision of the owner of the business, and not of a developer who has no time. Forgetting is not accepting.

## Examples

Three threats of the list:

| Threat | Impact | Ease | Decision |
|---|---|---|---|
| T5, becomes staff | High: the prices and documents of every company | High: a login and one extra field | Reduce, first |
| T9, fills the disk | Medium: the portal stops for hours, and no data is read or changed | High: a login and large files | Reduce, after the ones that expose data |
| T11, slow pages | Low: the others wait some seconds | Medium: a login, a slow page and many requests at once | Accept for six months, signed by the director of Nortefrio |

Now a new fact arrives: on the last day of each month, every supplier has to send an invoice by the portal before 18:00, or the payment waits another month. Which line changes?

## Expected results

T9 goes up to high impact: a supplier who fills the disk on that day delays the payment of all the others. T11 deserves another look too, because "some seconds" on a quiet day is not the same as in the last hour. The portal did not change. The business did, and because the reasons were written, it is easy to see which one became false.

## Common errors

Everything is high: compare the lines in pairs and ask "if I could fix only one, which?". Giving a low ease because "nobody would think of that": the attacker has time and the same pages as you. Deciding alone what the business accepts. Lowering a risk because its fix is hard: the size of the fix is another fact, so write it in another column.

## Safety

To know if an attack is easy, reason from the code, or try it in your own copy with the smallest proof. Never measure the ease on a system in use: filling a disk to see if it fills is the attack itself.

## Guided activity

1. Add the section `## Risks`, with impact, ease, reasons and decision for all your threats, or for T1 to T12.
2. Write the first three in order, with one sentence for each pair: why the first comes before the second, and the second before the third.
3. For T10, write what "reduce", "avoid" and "accept" would be in practice. Which one would you defend?

Compare with the [answer](../answers/README.md#ordering-by-risk).

## Summary

Order by impact and ease, in three levels, with the reason next to each one. Then decide: reduce, avoid, transfer or accept. A written reason can be checked and corrected, and it shows which line to change when the business changes.

## Navigation

[Guide](../../../README.md) · [Previous: Finding Threats with STRIDE](../finding-threats-with-stride/README.md) · [Next: Security Requirements](../security-requirements/README.md)

# Finding Threats with STRIDE

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Ask the six STRIDE questions at each boundary and write down the threats

## Prerequisites

[Trust Boundaries](../trust-boundaries/README.md), with the table of the boundaries. As optional depth, there is a [list of common risks of an API](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m05/api-security-risks/README.md).

## Concepts

"What can go wrong here?" is too open, and people answer with the last attack that they read about. STRIDE is a list of six questions that was created at Microsoft, which [describes it here](https://learn.microsoft.com/azure/security/develop/threat-modeling-tool-threats). Each letter is something that can go wrong, and each one breaks something that you want to be true:

| Letter | Question at the boundary | What it breaks |
|---|---|---|
| **S**poofing | Can someone pretend to be another person or system? | We know who it is |
| **T**ampering | Can someone change what they should not? | The data is right |
| **R**epudiation | Can someone do something and deny it later? | We can show what happened |
| **I**nformation disclosure | Can someone read what they should not? | Only the right people read it |
| **D**enial of service | Can someone stop it for the others? | It works when we need it |
| **E**levation of privilege | Can someone do more than their role allows? | Each one does only their part |

Take one boundary, ask the six, and go to the next. Write each threat as one sentence with an attacker, an action and an asset, and give it a number. "SQL injection" is not a threat: it is one way to do something. "A supplier reads the prices of a competitor" is a threat, and it stays true even if you do not know the way yet.

One threat may fit two letters. Do not discuss which one is right. The letters are there to make you ask, not to organize an archive.

## Examples

Ask the six questions at F5, where the carrier sends the notice of a delivery. This is the whole function, without its mark. Try to answer before you read the table:

```python
@router.post("/webhooks/deliveries")
def delivery(db: Database, notice: Delivery) -> dict[str, str]:
    """The carrier calls this address when a delivery changes."""
    db.execute("UPDATE orders SET status = ? WHERE id = ?", (notice.status, notice.order))
    return {"status": "received"}
```

## Expected results

| Letter | Answer at F5 |
|---|---|
| S | **T1.** Anyone sends a notice as if they were the carrier, and an order that never left looks delivered |
| T | The real carrier marks the wrong order, even one that is still `open` and that nobody approved. A note next to T1 |
| R | The carrier says "we never sent that notice", and the portal kept nothing to answer with. Another note |
| I | None found. The answer is the same for an order that exists and for one that does not |
| D | Many notices at the same time make the portal slow. It is possible at every entry, so write it once, for the whole portal |
| E | A person without a login changes the status of an order, which not even a supplier may do. The same as T1 |

Six questions gave one strong threat, some notes and one honest "none found". That is normal, and the "none found" is worth writing, because it says that someone asked.

## Common errors

Filling six cells by force: a weak threat hides a strong one. Writing the fix in the place of the threat, such as "there is no signature": the threat is what someone does without it. Stopping to test each idea: write first, test later. Asking only about the visitor: at F6, the portal itself is the one that goes out.

## Safety

This lesson is only thinking and writing. You may do it for a system that you work with, on paper and with your team. Testing whether a threat is real is another step, and it needs the permission of the owner.

## Guided activity

1. Add the section `## Threats`, with T1. Ask the six questions at F2, the supplier. This is the busiest boundary, so expect at least one threat for almost every letter.
2. Do the same at F6, the tracking address.
3. Find the strongest threat of F1 and the strongest of F4, thinking of the attackers of your table.

Do it without opening the attacks of the guide. Compare with the [answer](../answers/README.md#finding-threats-with-stride).

## Summary

STRIDE is six questions that you ask at each boundary: pretend, change, deny, read, stop, do more. Write each threat with an attacker, an action and an asset, and give it a number. "None found" is also an answer.

## Navigation

[Guide](../../../README.md) · [Previous: Trust Boundaries](../trust-boundaries/README.md) · [Next: Ordering by Risk](../ordering-by-risk/README.md)

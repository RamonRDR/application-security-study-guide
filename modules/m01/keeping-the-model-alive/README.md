# Keeping the Model Alive

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Update the threat model when a change adds an entry, a store or a partner

## Prerequisites

[Security Requirements](../security-requirements/README.md), with the seven sections of `threat-model.md` ready.

## Concepts

A threat model starts to become old on the day it is finished. The usual solution, "review everything once a year", fails twice: the changes of the year arrive without questions, and the review is so long that nobody does it. It costs less to ask three questions in each change, before the code:

1. **A new entry?** An address, a field, a file or a message that did not exist before.
2. **A new store?** Data that starts to be kept, or that is now kept in one more place.
3. **A new person or partner?** Someone who can now do something that they could not do before.

Three times "no" ends the conversation in one minute. One "yes" means: draw the new flow, ask the six questions only there, order the new threats and write the requirements. The model changes in the same pull request as the code, so that who reviews one reviews the other.

Other events also open the model: an incident, a flaw that someone found, a partner who leaves, and the date of a risk that was accepted.

## Examples

Nortefrio proposes: "suppliers will see their orders in a mobile application". It sounds like a new screen. Ask the three questions before you go on.

## Expected results

| Question | Answer | What goes into the model |
|---|---|---|
| Entry | Yes. An address that answers with the orders as data, and not as a page | A new flow. Threat: the answer carries fields that the screen does not show, and the owner of the phone reads them |
| Store | Yes. The phone keeps the session and perhaps the last orders | Threat: who finds a lost phone reads the prices, and the owner has no way to end that session |
| Person or partner | Yes, if there are notifications: a service of another company carries the text to the phone | Threat: "Order 3: 48000 cents" passes through that service and appears on a locked screen |

Two requirements come out before any code: "a person can end the session of a lost phone from another device" and "a notification says that an order changed, and never the price". The second is one sentence today. After the launch, it is a change in an application that people already installed.

## Common errors

Asking after the code is ready: the answer will be "it is too late". Opening the whole model for each change: people stop asking. Forgetting what leaves: when a function is removed, remove its flow, its key and its threats too. Believing that a complete model exists: you will measure the opposite now.

## Safety

The comparison below is a way to learn, and not a race. In a real team, a threat that nobody saw is a question for the process, "which question did we not ask?", and never a search for who is guilty. People who are afraid hide what they find.

## Guided activity

1. The proposal is: "a supplier may invite colleagues of the same company, with a link that the portal sends by email". Ask the three questions, and add to your model the new flow, at least three threats and two requirements.
2. Now open the list. The command below shows the 22 flaws. For each one, write "yes" if your model has this threat and points to this place, "partly" if it has the threat but by another way, or "no". If a name is not clear, look for its mark in `stockgate/0.1`.
3. For each "no", write which question would have found it. Is there anything in your model that is not in the list?

```bash
python -c "import json; print(*(f['module'] + ' ' + f['id'] for f in json.load(open('../application-security-study-guide/stockgate/flaws.json'))), sep='\n')"
```

Compare with the [answer](../answers/README.md#keeping-the-model-alive), and keep the file: each of the next modules closes some of its lines.

## Summary

For each change, ask if there is a new entry, a new store or a new person or partner. If there is, model only that part, in the same pull request. A model does not find every flaw. It tells you where to look, and each flaw that it missed gives you a better question.

## Navigation

[Guide](../../../README.md) · [Previous: Security Requirements](../security-requirements/README.md)

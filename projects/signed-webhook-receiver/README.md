# Signed Webhook Receiver

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Receive signed notices, refuse old and repeated ones and change the key without losing any.

**Level:** Mid-level · **Time:** 6-8 hours · **Before:** [Signed Webhooks](../../modules/m07/signed-webhooks/README.md), [Changing a Key in Use](../../modules/m06/changing-a-key-in-use/README.md)

## Context

A theater sells tickets, and a payment company tells it about each payment with a notice. Some people pay in parts, so a payment can have several notices. The notices are signed, and the receiver of the theater should check the signature.

It does not. Good notices were refused in the first week, nobody knew why, and somebody made the signature optional "until we understand". Money was also counted twice, some payments went back from `refunded` to `paid`, and one notice arrived before the box office had saved the payment, and was lost. Now the payment company asks you to change the key.

This is the contract with the company. It reads your status as an instruction:

| Your answer | What the company does |
|---|---|
| 200 | The notice was delivered. It is not sent again |
| 4xx | It is not sent again. It goes to a list that a person reads |
| 5xx, or no answer | It is sent again for three days, with the same `id`, a new time and a new signature |

## Requirements

1. `POST /notices` has the headers `Notice-Time`, in seconds since 1970, and `Notice-Signature`, the HMAC-SHA256 in hexadecimal of the time, a dot and the exact bytes of the body. Without a good signature, 401.
2. The time may differ from ours by 300 seconds, to both sides. More than this, or a time that is not a whole number, is 401.
3. The body has `id`, `payment`, `sequence`, `status` (`partial`, `paid` or `refunded`) and `amount` in cents, negative when money goes back. A signed body that does not have this form is 422. An unknown field is ignored.
4. Each `id` counts once, also three days later. A repeated one receives 200 and changes nothing.
5. The notices can arrive in any order. `received` is the sum of all the amounts, and `status` is the one of the highest `sequence`.
6. A payment that we do not know yet receives 503 with `Retry-After`. When the same notice returns and the payment exists, it counts.
7. A failure of ours, such as a busy database, is 5xx and leaves nothing half done.
8. `create_app` receives one or two keys, each with 32 characters or more, and accepts notices of any of them. With other keys it raises `ValueError`.
9. The log says which key signed a notice, by its position, and never the key.
10. `key-change.md` has the steps of the change, so that no notice receives 401 because of it. Write in any language.

## Start

Run both commands in the folder of the guide, with the environment of your Stockgate active. The first one creates the project beside the guide. The second one checks it as many times as you want, and never changes it:

```bash
python practice/exercise.py start m09/signed-webhook-receiver ../signed-webhook-receiver
python practice/exercise.py check m09/signed-webhook-receiver ../signed-webhook-receiver
```

The service receives its keys from the variable `WEBHOOK_KEYS`, with a comma between two of them. Create one only for practice, and start the service in the new folder. In Bash:

```bash
export WEBHOOK_KEYS=$(python -c "import secrets; print(secrets.token_hex(32))")
echo $WEBHOOK_KEYS
python -m app
```

In PowerShell:

```powershell
$env:WEBHOOK_KEYS = python -c "import secrets; print(secrets.token_hex(32))"
echo $env:WEBHOOK_KEYS
python -m app
```

The program `send.py` plays the company. In another terminal, start a payment and send a notice, with your key in the place of `KEY`:

```bash
python -c "import httpx2; print(httpx2.put('http://127.0.0.1:8010/payments/P-1').status_code)"
python send.py KEY P-1 1 partial 1500
```

`--id` repeats an identifier and `--age` makes a notice old. The payment is at `http://127.0.0.1:8010/payments/P-1`. Your first question is why this good notice receives 401. The answer is also the reason for the optional signature.

## What the checker sees

The checker plays a company with another program: other spaces, other order of the fields, and one field that you do not know. It moves the clock, changes the key in three steps, locks the database for a moment, and reads `status` and `received`.

It cannot see if you compare signatures in constant time, what your log says, or if your document is good: it only looks for a forgotten `TODO`. The [solution](solution/README.md) has an example of the document.

## Rubric

| Criterion | Needs work | Good | Very good |
|---|---|---|---|
| Proof of origin | Some way enters without a signature | Exact bytes, time included, constant time | Nothing reads the body before the check |
| Once, in any order | A repetition or a late notice changes the result | The final state is the same in every order | You can say why `id` and `sequence` are both necessary |
| Answers | Every problem has the same status | Each status causes the right action of the company | You thought about who reads the list of the 4xx |
| Change of the key | A step in which a good notice is refused | The receiver learns first and forgets last | Says how to know that each step ended, how to go back, and what changes if the key leaked |

## Extensions

1. The table `notices` only grows. When may you delete a line?
2. A payment has a typing mistake and will never exist here. What happens to its notice, and what would you improve?

---

[Guide](../../README.md) · [Solution](solution/README.md) · [Previous: Document Upload](../document-upload/README.md) · [Next: Inherited Service Review](../inherited-service-review/README.md)

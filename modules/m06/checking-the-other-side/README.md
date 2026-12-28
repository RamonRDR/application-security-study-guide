# Checking the Other Side

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Keep certificate checks on in a client and explain what is lost without them

## Prerequisites

[Numbers Nobody Can Guess](../numbers-nobody-can-guess/README.md) and the program `openssl`. Most Linux systems have it. On Windows, the script finds the one that comes with Git. If you have none, read the results below.

## Concepts

A program sends the key of the feed to a partner over HTTPS. One day it stops with `CERTIFICATE_VERIFY_FAILED`. Someone searches the message, finds `verify=False`, and the program works again. It would also work if it were talking to someone else.

HTTPS hides the conversation from the network. But hides it between you and whom? The certificate answers, and the client makes two checks before it sends anything:

- **Who signed it?** An authority that this machine trusts, directly or through others. The dates are checked here too.
- **Whose is it?** The name in the certificate is the name that you called. Anyone can have a valid certificate for a domain of their own.

In Python, `ssl.create_default_context()` makes both, and `urllib.request` does too, without any option. Turning them off keeps the encryption and loses the answer to "who". An attacker in the middle, such as the owner of a false Wi-Fi network, receives your key well encrypted.

Sometimes the error is legitimate: a company has its own authority for its internal servers, and your machine does not know it. The fix is to add that authority, and not to stop checking. For what else TLS protects, see [HTTPS and Certificates](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m05/https-tls/README.md), optional.

## Examples

Copy the folder of the lesson, from the folder that contains `application-security-study-guide`:

```bash
cp -r application-security-study-guide/practice/m06/checking-the-other-side my-tls
cd my-tls
```

The file `clients.py` has four ways to prepare a client. These are three of them:

```python
def no_checks(authority):
    """What `verify=False` does in other libraries."""
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    return context


def no_name(authority):
    """It checks who signed the certificate, and not whose certificate it is."""
    context = ssl.create_default_context(cafile=authority)
    context.check_hostname = False
    return context


def one_more_authority(authority):
    """Every check stays on, and the authority of the practice is accepted too."""
    context = ssl.create_default_context()
    context.load_verify_locations(authority)
    return context
```

The fourth, `default`, changes nothing. The program `try_clients.py` creates certificates in a temporary folder and starts three servers on `127.0.0.1`, one at a time. The `partner` is the right one. The `impostor` says that it is the same address, with a certificate of an authority that it invented. The `neighbor` has a real certificate of our authority, for another name. Each client tries to send a practice key to each server. Write down the twelve results that you expect, and run it:

```bash
python try_clients.py
```

## Expected results

```text
partner   default             refused: unable to get local issuer certificate
partner   no_checks           has the key
partner   no_name             has the key
partner   one_more_authority  has the key
impostor  default             refused: unable to get local issuer certificate
impostor  no_checks           has the key
impostor  no_name             refused: unable to get local issuer certificate
impostor  one_more_authority  refused: unable to get local issuer certificate
neighbor  default             refused: unable to get local issuer certificate
neighbor  no_checks           has the key
neighbor  no_name             has the key
neighbor  one_more_authority  refused: IP address mismatch, certificate is not valid for '127.0.0.1'.
```

Only the last client gives the key to the partner and to nobody else. `no_checks` gives it to all. `no_name` looks careful, and falls to anyone who has a certificate of the same authority. The first client is also safe: it refused the partner, and an error is better than a key in the wrong hands.

## Common errors

"It is only for tests": the line goes to production with the rest, so use an authority of tests there. "It is only the internal network": the attacker of M01 may be a colleague or an infected machine. Hiding the warning that the library shows about it: the hole is the same, and quieter. An error after months of normal work: the certificate probably expired, and the owner of the server has to renew it. "This program needs openssl": see the prerequisites.

## Safety

The private keys of the practice live for a second and are deleted with their folder. Never commit a private key, not even one of tests. And never add an authority to your whole system for an exercise: from then on, whoever has its key can imitate any site for you. Here, only one context trusts it.

## Guided activity

1. `one_more_authority` trusts the authorities of the machine and also ours. Write `only_ours`, a client that trusts only ours, and add it to `CLIENTS`. Predict its three results. When is it a better choice?
2. Four requests arrive in your team. Say what you do with each: (a) "expired certificate" at a partner, and the report must leave today; (b) an internal server with the authority of the company; (c) "certificate is not valid for" when you call the server by its number, such as `10.0.0.5`; (d) a program that turned the checks off two years ago and "never had a problem".
3. Write the words that you would search for in the code of your team to find checks that are off.

Compare with the [answer](../answers/README.md#checking-the-other-side).

## Summary

Encryption without a check of the other side protects the conversation with anyone, including the attacker. Keep the authority and the name checked. When a good server is refused, fix the certificate or add its authority to that client.

## Navigation

[Guide](../../../README.md) · [Previous: Numbers Nobody Can Guess](../numbers-nobody-can-guess/README.md) · [Next: Changing a Key in Use](../changing-a-key-in-use/README.md)

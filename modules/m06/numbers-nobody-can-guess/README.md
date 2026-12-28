# Numbers Nobody Can Guess

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Tell a random number for a game from a random number for a secret

## Prerequisites

[Upgrading Stored Passwords](../upgrading-stored-passwords/README.md).

## Concepts

`uq64lIdjEkmG0oVa8KtP` looks impossible to guess. It was made with the module `random` and the time of the clock, and a program finds it again in less than a second. How a code looks says nothing. What matters is how many different values it could have been.

A generator such as `random` starts from a number, the seed, and calculates all the others from it. The same seed gives the same sequence. This is useful in a game or in a simulation, because you can repeat it. For a secret, it means that whoever finds the seed has every code. Without a seed, Python takes one from the operating system, but whoever sees enough numbers can still calculate the next ones. The [documentation](https://docs.python.org/library/secrets.html) says that `random` is for modelling and simulation, and `secrets` for security.

We count the possible values in bits. Each bit doubles them:

| Value | Bits that an attacker does not know |
|---|---|
| A code made from the second of the last hour | About 12 |
| Six random digits | About 20 |
| UUID version 7 | At most 74. The rest is the time |
| UUID version 4 | At most 122 |
| `secrets.token_urlsafe(32)` | 256 |

A UUID is made to be unique, which is another job. Version 1 has the time and usually an address of the machine. [RFC 9562](https://datatracker.ietf.org/doc/html/rfc9562) says that a UUID must not be the thing that gives access. Use it to name an order, and use `secrets` to open a door.

## Examples

The script `practice/m06/numbers-nobody-can-guess/find_moment.py` makes a code of its own at a hidden second of the last hour, and then looks for it:

```python
def code_from_clock(moment):
    """It looks random: 20 letters and digits. The clock decides all of them."""
    generator = random.Random(moment)
    return "".join(generator.choice(LETTERS) for _ in range(20))


def find_moment(code, latest, seconds):
    """Try each second, from the latest one to the past. Return it, or None."""
    for moment in range(latest, latest - seconds, -1):
        if code_from_clock(moment) == code:
            return moment
    return None
```

```bash
python ../application-security-study-guide/practice/m06/numbers-nobody-can-guess/find_moment.py
```

Then look at two UUIDs of version 1, made one after the other. The number of the machine is invented here:

```bash
python -c "import uuid; [print(uuid.uuid1(node=0x020000000001)) for _ in range(2)]"
```

## Expected results

One run. The values change each time:

```text
random and the clock  uq64lIdjEkmG0oVa8KtP  found, made 549 seconds ago, after 0.01 s
secrets               JCub2ZlkgVeFtWt2zKRx  not found, after 0.04 s
```

The two codes have 20 characters and look the same. An hour has only 3600 seconds, so the first one had 3600 possible values. And these are the two UUIDs:

```text
2e53aca1-02de-11f2-82fc-020000000001
2e53e756-02de-11f2-ac11-020000000001
```

Only the beginning changed, by a small step of the clock.

## Common errors

Making the code longer with `random`: 200 letters from the same seed are still 3600 values. Calculating the SHA-256 of the time: anyone can calculate it too. Mixing the time with the name of the person: the name is known. Cutting `token_urlsafe(32)` to 6 characters because it is "too long": 36 bits are left. Using `random` in a test, or to choose a color: that is fine, and changing it gains nothing.

## Safety

The program finds only the code that it made itself. Do not try to find the codes of a real service, not even your own account: guessing against its form is an attack on it. In a service of your team, read the code that makes the value.

## Guided activity

1. Say if `random` is enough or if you need `secrets`: (a) the code of an invitation to the portal; (b) the order of the questions in an internal quiz; (c) prices for a test; (d) the name of a public link that shows an order without a login; (e) the wait, between 1 and 3 seconds, before a program tries again.
2. "Then I use the clock in milliseconds." From the time of your run, estimate how long the program needs to try a whole hour of milliseconds. How many bits are they? What if the attacker knows the minute of the code, because it came in an email?
3. Write `invitation_code()`: eight characters that a person reads on paper and types, without `0`, `O`, `1`, `I` and `L`. How many bits does it have, and what else does the form need?

Compare with the [answer](../answers/README.md#numbers-nobody-can-guess).

## Summary

Count how many values were possible, and do not look at the appearance. If someone gains access by guessing it, take it from `secrets`, with 256 bits when a program carries it. A shorter code needs a limit of tries. A UUID gives a name, not a permission.

## Navigation

[Guide](../../../README.md) · [Previous: Upgrading Stored Passwords](../upgrading-stored-passwords/README.md) · [Next: Checking the Other Side](../checking-the-other-side/README.md)

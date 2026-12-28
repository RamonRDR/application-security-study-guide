# Slow Regular Expressions

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Measure an expression that one short input can block and rewrite it

## Prerequisites

[Unsafe Deserialization](../unsafe-deserialization/README.md). This lesson uses a small script and does not change the portal.

## Concepts

A regular expression can also be the flaw. This one, for a phone, looks reasonable:

```text
([0-9]+[ -]?)+
```

Groups of digits, each with an optional separator. The problem is that the separator is optional. The text `111` can be one group of three, or `1` and `11`, or `11` and `1`, or three groups. When the text ends with a wrong character, the engine of Python goes back and tries every division before it says no. This is **backtracking**. Each new digit doubles the number of divisions.

A short text can then keep the processor busy for hours. The name of this attack is ReDoS, a denial of service by regular expression. In the portal, `change_profile` is an `async` function, so while the expression runs, that process answers nobody else.

Look for a repetition inside a repetition, or two repetitions side by side that accept the same characters. The question is: "can the same text be divided in more than one way?".

## Examples

The script `practice/m02/slow-regular-expressions/measure.py` compares that expression with this one:

```text
[0-9]+([ -][0-9]+)*[ -]?
```

Here the separator is required to start a new group, so there is only one way to divide the digits. The input is a row of digits followed by `x`. The script goes from 14 to 26 digits and stops at the first input that takes more than 0.2 seconds.

```bash
python ../application-security-study-guide/practice/m02/slow-regular-expressions/measure.py
```

## Expected results

One run on Linux, with Python 3.12. Your times will be different, and the growth will be similar:

```text
slow ([0-9]+[ -]?)+
  14 digits:      0.940 ms
  16 digits:      3.930 ms
  18 digits:     15.712 ms
  20 digits:     59.509 ms
  22 digits:    240.446 ms
fast [0-9]+([ -][0-9]+)*[ -]?
  14 digits:      0.004 ms
  16 digits:      0.001 ms
  18 digits:      0.001 ms
  20 digits:      0.001 ms
  22 digits:      0.001 ms
  24 digits:      0.001 ms
  26 digits:      0.002 ms
```

Two more digits cost four times more. At this rhythm, 40 digits would take about 17 hours. That number is a calculation, not a measurement, and you should not try to confirm it.

The defenses, in order:

1. **Limit the length before the expression.** It is cheap and helps with every expression, but 22 digits were already too many for the slow one.
2. **Rewrite it** so that each text has only one division.
3. **Do not use one**, if code is clearer. Often `split` and `isdigit` are enough.

The `PHONE` of the portal, `[0-9][0-9 -]{2,18}[0-9]`, has a single repetition, with a maximum. It refuses a long text quickly.

## Common errors

Testing only good phones: they match at the first try, and the slow expression looks fast. The input that hurts is the one that almost matches. Expecting a time limit: the module `re` of Python does not have one. Copying an expression from a page because it has many votes: measure it with a wrong character at the end.

## Safety

Keep the inputs short and grow slowly, as the script does. If a measurement hangs, press Ctrl+C. Never send such a text to a system that is not yours: stopping a service is damage, even "only to test".

## Guided activity

Three expressions, always used with `fullmatch`:

```text
A  ([0-9]+)*
B  [0-9 -]+
C  [0-9]+[0-9]+
```

1. Before measuring, say for each one if the same digits can be divided in more than one way.
2. Copy `measure.py` to your folder and put each expression in the place of `SLOW`. Which ones are slow?
3. For C only, change `SIZES` to `(1000, 2000, 4000, 8000)`. What do you see now?
4. Rewrite A and C so that they accept the same texts with one division.

Compare with the [answer](../answers/README.md#slow-regular-expressions).

## Summary

An expression is slow when the same text can be divided in many ways and then fails. Measure with growing inputs that almost match, limit the length first and rewrite until there is one division.

## Navigation

[Guide](../../../README.md) · [Previous: Unsafe Deserialization](../unsafe-deserialization/README.md) · [Next: Errors That Say Too Much](../errors-that-say-too-much/README.md)

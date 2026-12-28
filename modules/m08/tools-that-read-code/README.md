# Tools That Read Code

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Run a code scanner and tell its real findings from its silence

## Prerequisites

[Failing Safely](../../m07/failing-safely/README.md) and your folder `my-stockgate`, with the fixes of M07.

## Concepts

You found the flaws of the portal by reading, attacking and testing. Can a program do it? A code scanner reads the files without running them, and compares each line with a list of known bad forms: a query made by joining texts, a password written in the code, a command that goes through the shell. It is fast, it never gets tired, and it reads the file that nobody opened for a year.

It knows the form of the code, and not what the code is for. This gives two kinds of error:

- **False alarm.** The line has the bad form and is safe here. Each one costs the time of a person, and many of them teach the team to stop reading.
- **Silence.** The flaw is there and has no bad form. "A supplier may not open the order of another company" is a rule of Nortefrio. No list of bad lines has it.

So "no issues" means "none of the forms that I know", and never "safe". We use [Bandit](https://bandit.readthedocs.io/en/latest/), a scanner for Python.

## Examples

The tools of this module bring many packages, and the portal does not need them. Give them an environment of their own. In `my-stockgate`:

```bash
cp ../application-security-study-guide/stockgate/requirements/tools.txt requirements/
python -m venv .venv-tools
.venv-tools/bin/python -m pip install --require-hashes -r requirements/tools.txt
```

In PowerShell, only the last line changes. In all the commands of this module, write `Scripts` where you read `bin`:

```powershell
.venv-tools/Scripts/python -m pip install --require-hashes -r requirements/tools.txt
```

Before you look at your copy, measure the tool. The prototype `0.1` has 22 flaws, and `flaws.json` lists all of them. How many will Bandit find? Write your number, and run:

```bash
.venv-tools/bin/bandit -q -r ../application-security-study-guide/stockgate/0.1/app
.venv-tools/bin/bandit -q -r app
```

## Expected results

On the prototype, two warnings (shortened):

```text
>> Issue: [B608:hardcoded_sql_expressions] Possible SQL injection vector through string-based query construction.
   Severity: Medium   Confidence: Low
   Location: ../application-security-study-guide/stockgate/0.1/app/orders.py:33:14
>> Issue: [B608:hardcoded_sql_expressions] Possible SQL injection vector through string-based query construction.
   Severity: Medium   Confidence: Medium
   Location: ../application-security-study-guide/stockgate/0.1/app/people.py:26:25
```

The first is `sql-in-the-search`, found with "low" confidence. The second points to the line of `role-changed-by-the-profile`, for another reason: it sees texts joined in SQL, but the names of the columns come from the code. The real flaw, that a supplier may write the column `role`, is not in the message. The honest count is one flaw found, one line that deserved a look, and silence about the other 20.

Your own copy has four warnings, all B608, in `app/store.py`. You decide them in the activity. The commands of this module were run on Linux.

## Common errors

Writing `nosec` alone: it silences every rule on that line, so always write the code of the rule. Believing that a silenced line stays safe: `nosec` also silences the next mistake there. Changing good code only to please the tool. Reading "nosec encountered, but no failed test" as a finding: Bandit looks at a line in parts, and says that some of them had nothing to silence. Running it on the tests, where each `assert` gives a warning.

## Safety

The report of a scanner is a map of possible flaws with file and line. Do not publish it, and do not send the code of your company to an online scanner without permission.

## Guided activity

1. For each of the four warnings, find where each joined text comes from. Can a visitor choose any part of it? When the answer is no, put `# nosec B608` at the end of the line that the warning shows, and write the reason in the docstring of `app/store.py`. Run Bandit again.
2. The key of `key-in-the-code` was a fixed text, and Bandit said nothing. Create `try_names.py` with the two lines below, predict which one gives a warning, run Bandit on it and delete it.
3. In a copy of `store.py`, put the text of the visitor directly in the query of `search`, on the line that now has `nosec`: `LIKE '%{text}%'` in the place of `LIKE :text`. Run Bandit on the copy. What do you conclude, and what protects you?

```python
FEED_KEY = "practice-feed-key"
feed_token = "practice-feed-key"
```

Compare with the [answer](../answers/README.md#tools-that-read-code).

## Summary

A scanner knows bad forms of code, and not the rules of your business. Measure it on code whose flaws you know. Decide each warning, and write the reason and the code of the rule when you silence one. Its silence is not proof, so the tests and the review stay.

## Navigation

[Guide](../../../README.md) · [Next: Packages You Depend On](../packages-you-depend-on/README.md)

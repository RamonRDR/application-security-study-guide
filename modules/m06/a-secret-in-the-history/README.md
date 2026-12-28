# A Secret in the History

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Find a secret in the code and in the Git history and act in the right order

## Prerequisites

[Changing a Key in Use](../changing-a-key-in-use/README.md) and Git.

## Concepts

You took the key out of the code and made a commit. Someone says "it is fixed". But Git keeps every version, and this is its job. Whoever has the repository opens the commit of last month and reads the key. If the repository was public for one minute, a program may already have copied it.

The order of the actions matters more than the speed of each one:

1. **Change the secret.** Create another one and make the old one stop working. From here on, the text in the history opens nothing. The last lesson showed how.
2. **Check its use.** Look in the logs of the service for who used it, from when it entered the repository until it stopped working. The answer says if there is a larger incident.
3. **Look for the others.** The same person, in the same week, may have done it in another file or branch.
4. **Only then, think about the history.** Rewriting it changes the commits of everyone and does not reach the clones, the forks and the backups. The [documentation of GitHub](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository) also says to change the secret first, and that after this a rewrite is often not needed.

Data that cannot be changed is different. A list of phones in the history cannot be "rotated", so there the rewrite may be worth its cost.

## Examples

The script `make_history.py` creates a small repository with an invented key that someone "deleted". Run it from `my-stockgate`, and enter the new folder:

```bash
python ../application-security-study-guide/practice/m06/a-secret-in-the-history/make_history.py ../history-practice
cd ../history-practice
git log --oneline
cat send.py
```

The code is clean today. All the invented secrets of the practice start with `practice-only`. Search in two places: `git grep` reads the files of now, and `git log -S` finds the commits where the number of times that a text appears changed. `--all` includes every branch:

```bash
git grep -n practice-only
git log --all --oneline -S practice-only
```

## Expected results

The dates are fixed, so your commits have the same numbers:

```text
37b2296 Describe the reports
9b34a39 Remove the key from the code
823dfe2 Explain how to test
9297f80 Send the report of the month
ba04ae6 Start the reports
```

The first search finds the key in a file that nobody remembered, and it is there today:

```text
notes.txt:1:To test by hand, use the header X-Report-Key: practice-only-blue-otter
```

The second finds four commits. One of them, `1ee8368`, was not in the list above:

```text
9b34a39 Remove the key from the code
1ee8368 Try the new server
823dfe2 Explain how to test
9297f80 Send the report of the month
```

## Common errors

Searching only in the files of now: the main case of this lesson does not appear. Forgetting `--all`: the branch that nobody merged does not appear. Making the repository private and stopping there: the copies made before are still outside. Rewriting the history first: the key still works during all that work. "already exists" in the script: delete the folder `history-practice` or choose another name.

## Safety

Search only in repositories that you may read, and never try a key that you found, not even "to see if it works": using it is an access without permission. In the report, write the place and the first letters, never the whole value. When you search for a real secret, the command stays in the history of the terminal, so search for a part of it.

## Guided activity

1. Use `git show` with the numbers of the commits. How many different secrets are there, where is each one, and from which commit to which one was each in the code?
2. Now you do not know the prefix. Find both with `git log --all --oneline -G "(KEY|PASSWORD|TOKEN)"`, and say what this search finds without need and what it misses.
3. Predict what each of the last two commands shows, and then run all of them:

```bash
git clone --quiet . ../copy-practice
git branch -D try-new-server
git log --all --oneline -S practice-only-green
git -C ../copy-practice log --all --oneline -S practice-only-green
git show --oneline --stat 1ee8368
```

4. The key of the reports is real, and today is Friday, 17:00. Write your first five actions, in order.

Compare with the [answer](../answers/README.md#a-secret-in-the-history).

## Summary

A commit that removes a secret does not remove it from the past. Change the secret, check who used it, look for others in every branch, and only then decide about the history. Nobody can call back a copy.

## Navigation

[Guide](../../../README.md) · [Previous: Changing a Key in Use](../changing-a-key-in-use/README.md) · [Next: Keeping Less Personal Data](../keeping-less-personal-data/README.md)

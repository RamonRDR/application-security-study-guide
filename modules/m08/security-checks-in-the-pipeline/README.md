# Security Checks in the Pipeline

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Choose which security checks stop a change and which only inform

## Prerequisites

[A List of Components](../a-list-of-components/README.md). You only read the workflow in this lesson: your folder is not on GitHub, and nothing here asks you to put it there.

## Concepts

You now have tests, a scanner, an audit and a list of components. All of them depend on someone remembering to run them, and people forget most on the day of the hurry. So a pipeline runs them at each change. Then comes the harder question: when a check fails, does the change stop?

Stopping has a price. A check that stops good changes teaches people to go around it, and then it does not stop the bad ones either. A check may block when the three answers are yes:

1. Does the result depend only on the change? The same code should give the same answer today and tomorrow.
2. Can the author of the change fix it now, in that change?
3. Is a failure almost always a real problem?

Everything else informs. But information without a reader is noise, so each check that only informs needs the name of who reads it, and how fast.

## Examples

Open `stockgate/1.0/.github/workflows/security.yml` in the clone. It has two jobs. These are the commands that decide:

| Job | Command | Depends on | Decision |
|---|---|---|---|
| `checks` | `python -m pytest -q` | The change | Stops |
| `checks` | `bandit -q -r app` | The change | Stops |
| `packages` | `pip-audit` on `runtime.txt` | The public list of that day | Informs |

Why does the audit only inform? If it stopped changes, a flaw published this morning would stop a colleague who only corrects a text, and the fix may not even exist yet. For the same reason, the audit also runs every Monday: a package without any change can have a new known flaw.

The file does not say which job is required. That is a setting of the repository, the [required status checks](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) of a protected branch. Without it, both jobs only inform.

The pipeline runs code from other people, so it is also a target. Look for these lines:

- `permissions: contents: read`: a job that is attacked cannot change the repository.
- `uses: actions/checkout@` and 40 characters: this exact code, and not a name such as `v7` that its owner can move.
- `persist-credentials: false`: the token of the job does not stay for the next steps.
- `--require-hashes` and `timeout-minutes`: the packages that we tested, and an end for a job that hangs.

The commands are the same that you have, so run the required job on your machine:

```bash
python -m pytest -q
.venv-tools/bin/bandit -q -r app
echo $?
```

In PowerShell, the last line is `echo $LASTEXITCODE`.

## Expected results

The tests pass, and Bandit ends with `0`, after the four decisions of the first lesson. Before them, it ended with `1`, and the job would stop every change, including the good ones. We ran the commands of the two jobs on Linux, with stage 1.0, and not the workflow on GitHub.

## Common errors

Turning on a scanner as required on the first day, with 200 old findings: decide the old ones first, or start by informing. Making a check pass with `|| true`: it is green forever and says nothing. Adding a secret of production to a job that runs the code of any change. Counting checks as if more were always safer: ten that nobody reads protect less than two.

## Safety

The log of a job in a public repository can be read by anyone. A finding there tells the world where the flaw is, before you fix it. Do not print secrets, and think about who sees the reports.

## Guided activity

1. For each check, choose between stopping the change, informing or staying out of the pipeline. Write the reason, and who reads it when it only informs: (a) the test of the role table of M04; (b) a search for keys in the lines of the change; (c) a page that measures how "secure" the code is from 0 to 100; (d) the hashes of the packages; (e) an attack of 40 minutes against a test copy of the portal; (f) a rule of the scanner that was wrong in 9 of its last 10 warnings.
2. The job `packages` has been red for three weeks, and everyone merges anyway. A colleague proposes to make it required, "so that people take it seriously". Another proposes to delete it. What do you do, today and after today?

Compare with the [answer](../answers/README.md#security-checks-in-the-pipeline).

## Summary

The pipeline remembers what people forget. A check stops a change when its result depends only on the change, the author can fix it and it is rarely wrong. The others inform a person with a name and a deadline. The pipeline itself needs few permissions and fixed versions.

## Navigation

[Guide](../../../README.md) · [Previous: A List of Components](../a-list-of-components/README.md) · [Next: Events Worth an Alert](../events-worth-an-alert/README.md)

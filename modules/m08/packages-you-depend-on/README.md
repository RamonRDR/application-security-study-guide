# Packages You Depend On

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Check the packages for known flaws and decide what to update first

## Prerequisites

[Tools That Read Code](../tools-that-read-code/README.md), with the environment `.venv-tools`.

## Concepts

You wrote about a thousand lines of the portal. FastAPI, Jinja2 and the others bring many more, and a flaw there is a flaw of your portal. You did not write them, but you can know when someone publishes a flaw in them, and decide what to do.

Two questions look alike and have different tools:

- **Is this the same file that we tested?** The hashes of M00 answer it. A file changed on the way is refused, and a package that is not in the list does not enter by accident.
- **Does this version have a known flaw?** A tool such as pip-audit compares each name and version with a public list. The answer changes with the day, even if your code does not.

Neither one sees a flaw that nobody published, or a package that was harmful from its first day. That is why a new package is a decision, as in the [software supply chain](https://github.com/RamonRDR/git-study-guide/blob/v1.0.0/security/10-software-supply-chain/README.md), optional.

When there are several findings, order them by four facts:

- **Reach.** Does your portal call the part with the flaw, with data of a visitor? Does it need a login?
- **Severity.** What does the attacker gain? The published number is about a general case, and not about your portal.
- **Known exploitation.** Is someone already using it? CISA keeps a [catalog](https://www.cisa.gov/known-exploited-vulnerabilities) of them, and [EPSS](https://www.first.org/epss/) estimates the chance for the next 30 days.
- **Cost.** A small update that passes the tests can go today. A new major version needs a plan, and maybe a temporary protection until then.

## Examples

Audit the packages that the portal uses when it runs:

```bash
.venv-tools/bin/pip-audit --require-hashes --disable-pip -r requirements/runtime.txt
```

To see findings without any danger, create `old-versions.txt` with these two lines. The file is only read by the tool. **Never install it**:

```text
jinja2==3.1.5
python-multipart==0.0.29
```

```bash
.venv-tools/bin/pip-audit --no-deps --disable-pip --aliases on --desc off -r old-versions.txt
```

## Expected results

On December 28, 2026, the first command answered `No known vulnerabilities found`. Yours may answer something else, and that is the point: the list grows every day. The second one found this, on the same day (we removed two warnings and the repeated lines):

```text
Name             Version ID              Fix Versions Aliases
---------------- ------- --------------- ------------ -----------------------------------
jinja2           3.1.5   PYSEC-2026-1471 3.1.6        GHSA-cpwx-vrp4-4pq7, CVE-2025-27516
python-multipart 0.0.29  PYSEC-2026-3040 0.0.31       CVE-2026-53540, GHSA-v9pg-7xvm-68hf
python-multipart 0.0.29  PYSEC-2026-3036 0.0.30       GHSA-5rvq-cxj2-64vf, CVE-2026-53539
python-multipart 0.0.29  PYSEC-2026-3037 0.0.30       GHSA-6jv3-5f52-599m, CVE-2026-53538
```

The tool showed each finding twice, so the total that it printed, 8, means 4 flaws. One flaw has several names, because different lists number it. Both commands end with a code: 0 without findings and 1 with them.

## Common errors

Ordering only by the number of severity: a "critical" in a part that you never call can wait for a "medium" at the login page. Updating everything at once with `--fix`: when something breaks, you do not know which package did it. Updating without reading what changed. Ignoring a finding forever, without a reason and a date. Auditing only `runtime.txt` and forgetting that the packages of the tests also run on your machine.

## Safety

To learn about a flaw of a package, read its page and look at your code. Do not install the old version, and do not run a program from the internet that "proves" the flaw. The audit sends the names and versions of your packages to a public service, so ask before you do it with private packages.

## Guided activity

1. Imagine that the portal uses the two old versions. Run the last command with `--desc on` and read each description. For each one of the four flaws, search your `app` and write its reach. Hints: who reads the forms of the portal, and does any page need a login for that? Is there still a sandbox for templates?
2. Write the order in which you would update, with one sentence of reason for each step, and what you do before and after each update.
3. Copy the line of `h11` and its second hash from `requirements/runtime.txt` to `changed.txt`, in a single line, and change the last digit of the hash. Predict the answer of the command below. Which of the two questions of this lesson does it answer?

```bash
.venv-tools/bin/python -m pip install --dry-run --no-deps --require-hashes -r changed.txt
```

Compare with the [answer](../answers/README.md#packages-you-depend-on).

## Summary

The hashes say that the file is the same, and the audit says what is known about it today. Repeat the audit even when the code does not change. Order the findings by reach, severity, known exploitation and cost, read before you update, and give a reason and a date to what waits.

## Navigation

[Guide](../../../README.md) · [Previous: Tools That Read Code](../tools-that-read-code/README.md) · [Next: A List of Components](../a-list-of-components/README.md)

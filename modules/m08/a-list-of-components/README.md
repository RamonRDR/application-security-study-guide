# A List of Components

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Produce an SBOM and use it to answer whether a new flaw affects you

## Prerequisites

[Packages You Depend On](../packages-you-depend-on/README.md), with `.venv-tools` and the file `old-versions.txt`.

## Concepts

Friday, 17:00. The news talks about a flaw in a package that "everyone uses", and the director of Nortefrio asks: "Are we affected?" With one portal, you open one file. With ten systems, and three versions of each one still in use somewhere, you spend the night looking. The question should take a minute.

An SBOM, a software bill of materials, is a list of the components of one version of a program: name, version, hashes and an identifier, in a format that programs read. We use [CycloneDX](https://cyclonedx.org/) in JSON. Make the list when you publish a version, and keep it together with that version. A list made today from the main branch says nothing about the version that a customer installed in March.

The list answers "do we have it?". It does not answer:

- **Can an attacker reach it?** That is the work of the last lesson. When you know the answer, a [VEX](https://cyclonedx.org/capabilities/vex/) document tells your customers, in the same kind of format, if the flaw can be exploited in your product.
- **What is outside the list?** It has what the tool could see. Ours is made from `runtime.txt`, so it does not have Python, SQLite or the operating system.

## Examples

Make two lists: one of your portal, and one that plays the part of an old version still in use:

```bash
.venv-tools/bin/cyclonedx-py requirements requirements/runtime.txt --output-reproducible -o sbom-1.0.json
.venv-tools/bin/cyclonedx-py requirements old-versions.txt --output-reproducible -o sbom-old.json
```

With `--output-reproducible`, the same input gives the same file, so a difference between two lists is a real difference. Open `sbom-1.0.json` and find `jinja2`. This is one component (shortened):

```json
{
  "name": "jinja2",
  "purl": "pkg:pypi/jinja2@3.1.6",
  "type": "library",
  "version": "3.1.6"
}
```

A person does not read this file, a program does. Read `practice/m08/a-list-of-components/affected.py`. Its most important function compares versions as numbers:

```python
def number(version):
    """3.1.10 is newer than 3.1.9, and as texts it would be older. A version with letters needs a person."""
    if not re.fullmatch(r"[0-9]+(\.[0-9]+)*", version):
        raise ValueError("I cannot compare the version %r" % version)
    parts = [int(part) for part in version.split(".")]
    while parts and parts[-1] == 0:
        parts.pop()
    return parts
```

Now ask both lists about the flaw of Jinja2, fixed in 3.1.6:

```bash
python ../application-security-study-guide/practice/m08/a-list-of-components/affected.py jinja2 3.1.6 sbom-1.0.json sbom-old.json
```

## Expected results

```text
sbom-1.0.json: jinja2 3.1.6, not older than 3.1.6
sbom-old.json: jinja2 3.1.5, OLDER than 3.1.6
```

You have the answer for each version in one second: the portal of today does not have the flaw, and the old version does. The portal has 17 components, and `runtime.in` asks for only a few of them. The others came with those, and they count in the same way.

## Common errors

Comparing versions as texts. Making the list once and never again. Keeping only the newest one, when older versions are still in use. Reading "is not in the list" as "we are not affected": the name may be written in another way, or the component may be outside what the tool sees. Answering "we are affected" only because the package is there, before looking at the reach.

## Safety

The list also helps an attacker who wants to know which old packages you have. Give it to customers who need it, and do not serve it in a page of the portal. Hiding it is not a defense either: update the packages.

## Guided activity

1. Today someone publishes three invented flaws: in `starlette` before 1.11.10, in `typing_extensions` before 4.9, and in `h11` before 0.16.0. For each one, predict if your portal is affected, and then ask the program. In which one would a comparison of texts give the wrong answer?
2. Someone publishes a flaw in SQLite. Ask the program about `sqlite`. What does its answer mean, and how do you find the version that the portal uses?
3. Write the answer to the director about the flaw of Jinja2, in at most four sentences, for someone who does not program.

Compare with the [answer](../answers/README.md#a-list-of-components).

## Summary

An SBOM is the list of components of one published version. Keep one for each version, and let a program compare the numbers. The list says what you have. The reach, and what the tool could not see, still need a person.

## Navigation

[Guide](../../../README.md) · [Previous: Packages You Depend On](../packages-you-depend-on/README.md) · [Next: Security Checks in the Pipeline](../security-checks-in-the-pipeline/README.md)

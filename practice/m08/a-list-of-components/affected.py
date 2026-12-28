"""Ask lists of components (CycloneDX, JSON) if they have a package older than a version.

    python affected.py jinja2 3.1.6 sbom.json

It ends with 1 when a list has it, and with 2 when it cannot answer.
"""
import json
import re
import sys
from pathlib import Path


def number(version):
    """3.1.10 is newer than 3.1.9, and as texts it would be older. A version with letters needs a person."""
    if not re.fullmatch(r"[0-9]+(\.[0-9]+)*", version):
        raise ValueError("I cannot compare the version %r" % version)
    parts = [int(part) for part in version.split(".")]
    while parts and parts[-1] == 0:
        parts.pop()
    return parts


def same_name(name):
    """For Python, Typing_Extensions and typing-extensions are the same package."""
    return re.sub(r"[-_.]+", "-", name).lower()


def versions(sbom, package):
    if sbom.get("bomFormat") != "CycloneDX" or not sbom.get("components"):
        raise ValueError("this is not a CycloneDX list with components")
    return [part["version"] for part in sbom["components"] if same_name(part["name"]) == same_name(package)]


def main(arguments):
    if len(arguments) < 3:
        print(__doc__)
        return 2
    package, fixed, *files = arguments
    affected = False
    try:
        for name in files:
            found = versions(json.loads(Path(name).read_text(encoding="utf-8")), package)
            if not found:
                print("%s: %s is not in the list" % (name, package))
            for version in found:
                old = number(version) < number(fixed)
                affected = affected or old
                print("%s: %s %s, %s" % (name, package, version, "OLDER than " + fixed if old else "not older than " + fixed))
    except (OSError, ValueError, KeyError) as error:
        print("no answer: %s" % error)
        return 2
    return int(affected)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

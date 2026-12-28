"""Checks of the published lessons and of the reference in the three languages. Standard library only.

"read" returns the text of a path: from the disk in the tests, or from a snapshot in the consumer.
"""
import re

from scripts.validate_curriculum import LOCALES

SUFFIX = {"en": "", "pt-BR": ".pt-BR", "es": ".es"}
LABELS = {
    "en": ("Form", "Example", "Caution", "Learn", "Documentation"),
    "pt-BR": ("Forma", "Exemplo", "Cuidado", "Aprenda", "Documentação"),
    "es": ("Forma", "Ejemplo", "Cuidado", "Aprende", "Documentación"),
}

FENCE = re.compile(r"^```(\w*)\n(.*?)^```$", re.MULTILINE | re.DOTALL)
# Other ways to write code in Markdown: other fences, indented lines and HTML.
OTHER_CODE = re.compile(r"```|~~~|^(?: {4}| {0,3}\t)|^\s*<|<(?:pre|code)\b", re.MULTILINE | re.IGNORECASE)
ANSWER = re.compile(r"\(\.\./answers/(README[^)#]*)#([^)]+)\)")
OTHER_GUIDE = re.compile(r"github\.com/RamonRDR/[^)\s]+/README([^)\s/]*)\.md")
CODE = re.compile(r"^```[a-z]+\n.*?\n```$", re.DOTALL | re.MULTILINE)
LINKS = re.compile(r"\]\(\.\./\.\./modules/([a-z0-9/-]+)/README((?:\.[A-Za-z-]+)?)\.md\) · \[[^]]+\]\((https://[^)\s]+)\)$", re.MULTILINE)


def format_errors(path, read):
    """Accept one format of code block, so the comparison between languages sees all the code."""
    if OTHER_CODE.search(FENCE.sub("", read(path))):
        return [path + ": code blocks need three backticks at the start of the line"]
    return []


def published(manifest, kind):
    return [entry for module in manifest["modules"] for entry in module["entries"]
            if entry["type"] == kind and entry["status"] == "published"]


def slug(title):
    return re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")


def answers_path(entry, locale):
    return "modules/%s/answers/README%s.md" % (entry["moduleId"].lower(), SUFFIX[locale])


def lesson_errors(entries, read):
    """Require the same code in every language, links in the same language, and in each lesson a link to its own answer."""
    errors = []
    for entry in entries:
        for paths in (entry["localizedPaths"], {locale: answers_path(entry, locale) for locale in LOCALES}):
            english = FENCE.findall(read(paths["en"]))
            for locale, path in paths.items():
                errors += format_errors(path, read)
                if FENCE.findall(read(path)) != english:
                    errors.append(path + ": the code differs from the English page")
                if not set(OTHER_GUIDE.findall(read(path))) <= {SUFFIX[locale]}:
                    errors.append(path + ": a link to another guide changes the language")
        for locale in LOCALES:
            path, title = entry["localizedPaths"][locale], entry["titles"][locale]
            if (set(ANSWER.findall(read(path))) != {("README%s.md" % SUFFIX[locale], slug(title))}
                    or "\n## %s\n" % title not in read(answers_path(entry, locale))):
                errors.append(path + ": a link to its own answer is required")
    return errors


def entries_of(text):
    """Split a page of the reference into its entries: the heading and the rest, until the line of the navigation."""
    parts = re.split(r"^## ", text.rsplit("\n---\n", 1)[0], flags=re.MULTILINE)[1:]
    return [part.partition("\n")[::2] for part in parts]


def entry_errors(body, locale):
    """The five fields, once each and in this order."""
    form, example, caution, learn, documentation = LABELS[locale]
    marks = [f"\n**{form}**\n", f"\n**{example}**\n", f"\n**{caution}:** ", f"\n**{learn}:** [", f" · [{documentation}]("]
    places = [body.find(mark) for mark in marks]
    if any(body.count(mark) != 1 for mark in marks) or places != sorted(places) or not body[:places[0]].strip():
        return ["missing or repeated field"]
    errors = [] if len(CODE.findall(body)) == 2 else ["it needs two blocks of code"]
    links = [suffix for _, suffix, _ in LINKS.findall(body)]
    return errors + ([] if links == [SUFFIX[locale]] else ["it needs a lesson in the same language and an official page"])


def reference_errors(categories, lessons, read):
    """Require the planned number of entries, each one complete, unique and equal in every language."""
    known = {lesson["id"].replace(".", "/", 1) for lesson in lessons}
    errors, seen = [], set()
    for category in categories:
        same = {}
        for locale in LOCALES:
            path = category["localizedPaths"][locale]
            entries = entries_of(read(path))
            errors += format_errors(path, read)
            if len(entries) != category["targetEntries"]:
                errors.append("%s: wrong number of entries: %d" % (path, len(entries)))
            errors += ["%s: %s: %s" % (path, heading, error) for heading, body in entries for error in entry_errors(body, locale)]
            same[locale] = [(heading, CODE.findall(body), [(lesson, page) for lesson, _, page in LINKS.findall(body)])
                            for heading, body in entries]
            if same[locale] != same["en"]:
                errors.append(path + ": the entries differ from the English page")
        for heading, _, links in same["en"]:
            if heading in seen:
                errors.append("repeated entry: " + heading)
            seen.add(heading)
            errors += ["%s: unknown lesson: %s" % (heading, lesson) for lesson, _ in links if lesson not in known]
    return errors

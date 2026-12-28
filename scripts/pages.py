"""The format of the code blocks in the pages. Standard library only."""
import re

FENCE = re.compile(r"^```(\w*)\n(.*?)^```$", re.MULTILINE | re.DOTALL)
# Other ways to write code in Markdown: other fences, indented lines and HTML.
OTHER_CODE = re.compile(r"```|~~~|^(?: {4}| {0,3}\t)|^\s*<|<(?:pre|code)\b", re.MULTILINE | re.IGNORECASE)


def format_errors(path, read):
    """Accept one format of code block, so the comparison between languages sees all the code."""
    if OTHER_CODE.search(FENCE.sub("", read(path))):
        return [path + ": code blocks need three backticks at the start of the line"]
    return []

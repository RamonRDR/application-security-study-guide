"""Create a small Git repository with an invented key that someone committed and later "deleted".

    python make_history.py FOLDER

The folder must not exist yet. The key opens nothing.
"""
import os
import subprocess
import sys
from pathlib import Path

KEY = "practice-only-" + "blue-otter"
OTHER = "practice-only-" + "green-heron"
START = 1_790_000_000

WITH_KEY = '"""Send the report of the month."""\nREPORT_KEY = "%s"\n' % KEY
WITHOUT_KEY = '"""Send the report of the month."""\nimport os\n\nREPORT_KEY = os.environ["REPORT_KEY"]\n'

# Branch, message, file and its text.
COMMITS = (
    ("main", "Start the reports", "README.md", "# Reports\n"),
    ("main", "Send the report of the month", "send.py", WITH_KEY),
    ("main", "Explain how to test", "notes.txt", "To test by hand, use the header X-Report-Key: %s\n" % KEY),
    ("try-new-server", "Try the new server", "try_server.py", 'SERVER_PASSWORD = "%s"\n' % OTHER),
    ("main", "Remove the key from the code", "send.py", WITHOUT_KEY),
    ("main", "Describe the reports", "README.md", "# Reports\n\nOne report each month.\n"),
)


def git(folder, *arguments, moment=START):
    # The same names and dates every time, so every learner sees the same commits.
    environment = {**os.environ, "GIT_AUTHOR_DATE": "%d +0000" % moment, "GIT_COMMITTER_DATE": "%d +0000" % moment}
    for role in ("AUTHOR", "COMMITTER"):
        environment["GIT_%s_NAME" % role] = "Practice"
        environment["GIT_%s_EMAIL" % role] = "practice@example.com"
    subprocess.run(["git", "-c", "core.autocrlf=false", "-c", "commit.gpgsign=false", *arguments],
                   cwd=folder, env=environment, check=True, capture_output=True, timeout=30)


def make(folder):
    folder.mkdir(parents=True)
    git(folder, "init", "--template=", "--object-format=sha1")
    git(folder, "symbolic-ref", "HEAD", "refs/heads/main")
    current = "main"
    for number, (branch, message, name, text) in enumerate(COMMITS):
        if branch != current:
            git(folder, "checkout", *(["-b"] if branch != "main" else []), branch)
            current = branch
        (folder / name).write_bytes(text.encode())
        git(folder, "add", name)
        git(folder, "commit", "-m", message, moment=START + number * 86400)


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = Path(sys.argv[1])
    if folder.exists():
        raise SystemExit("%s already exists. Choose another name" % folder)
    make(folder)
    print("Created", folder)


if __name__ == "__main__":
    main()

"""Three ways to call labels.py with a text of a visitor. Only the last one is right.

    python find_label.py shell "tape && echo this also ran"
"""
import subprocess
import sys
from pathlib import Path

PROGRAM = Path(__file__).with_name("labels.py")


def with_shell(text):
    """Wrong: the shell reads the whole line, with the text of the visitor in it."""
    return subprocess.run(f'"{sys.executable}" "{PROGRAM}" {text}', shell=True,
                          capture_output=True, text=True, timeout=10)


def with_list(text):
    """Better: there is no shell, but the text can still be an option."""
    return subprocess.run([sys.executable, str(PROGRAM), text], capture_output=True, text=True, timeout=10)


def with_separator(text):
    """After --, labels.py reads no more options."""
    return subprocess.run([sys.executable, str(PROGRAM), "--", text], capture_output=True, text=True, timeout=10)


WAYS = {"shell": with_shell, "list": with_list, "separator": with_separator}

if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in WAYS:
        sys.exit("usage: python find_label.py shell|list|separator TEXT")
    result = WAYS[sys.argv[1]](sys.argv[2])
    print((result.stdout + result.stderr).strip() or "(nothing found)")

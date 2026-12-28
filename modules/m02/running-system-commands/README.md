# Running System Commands

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Call another program without a shell and without letting an input become an option

## Prerequisites

[SQL Injection in the Portal](../sql-injection-in-the-portal/README.md). This lesson uses a small script and does not change the portal.

## Concepts

Sometimes a backend calls another program: to convert an image, print a label or make a backup. There are two interpreters on the way.

- **The shell** (`sh`, `cmd.exe`) reads one line of text and splits it. For it, `&&` starts a second command. In Python, it enters only when you ask, with `shell=True` or `os.system`.
- **The program itself** reads its arguments. By convention, one that starts with `-` is an option. So a value can change what the program does, even without a shell.

The first defense is a list of arguments: Python gives each item to the program and no shell reads them. The second is `--`, which many programs understand as "no more options from here". If the program does not have it, refuse values that start with `-`.

Before both, ask if you need the other program. A library does the same work without any command line.

## Examples

In `practice/m02/running-system-commands`, the program `labels.py` prints the labels of Serra Azul that contain a text. Its option `--every-company` is for the staff. The script `find_label.py` calls it in three ways:

```python
subprocess.run(f'"{sys.executable}" "{PROGRAM}" {text}', shell=True, ...)
subprocess.run([sys.executable, str(PROGRAM), text], ...)
subprocess.run([sys.executable, str(PROGRAM), "--", text], ...)
```

`sys.executable` is the Python that is running, so the example works on Linux and on Windows. Go to the folder of the script, predict each result and run:

```bash
cd ../application-security-study-guide/practice/m02/running-system-commands
python find_label.py shell "tape && echo this also ran"
python find_label.py list "tape && echo this also ran"
python find_label.py list "--every-company"
python find_label.py separator "--every-company"
```

## Expected results

```text
Serra Azul: Packing tape
this also ran

(nothing found)

Serra Azul: Paper boxes
Serra Azul: Packing tape
Vale Verde: Wooden pallets
Vale Verde: Labels

(nothing found)
```

The blank lines separate the four commands. With the shell, the visitor ran a second command, and it could be any command that the user of the server can run. With the list, the same text is only a strange search. But the list did not stop the third command: the visitor received the labels of the competitor, with no strange character. After `--`, the program looks for a label with the text `--every-company` and finds none.

These outputs are from Linux. The three functions also have tests, which the project runs on Linux and Windows at each change.

## Common errors

Putting quotes around the text and keeping the shell: the visitor can send a quote. `shlex.quote` solves it for the shells of Linux and macOS, not for `cmd.exe`. Using `text.split()` to make the list: spaces of the visitor create new arguments. Calling a `.bat` or `.cmd` file on Windows: the system may start a shell even with a list, as [the documentation of Python warns](https://docs.python.org/3/library/subprocess.html). Forgetting `timeout`: a program that waits forever holds the request.

## Safety

The second command of the proof is `echo`, which only prints. That is enough. Run it only in your terminal, and never put `find_label.py` behind an address.

## Guided activity

A colleague wants the portal to make a compressed copy of a document. Review this code:

```python
def pack(folder, name):
    os.system(f"cd {folder} && tar -czf copy.tar.gz {name}")
```

1. Which parts can a visitor choose? Give one harmless name that proves each of the two problems of this lesson.
2. Rewrite it with `subprocess.run`, without a shell, without `cd` and with a time limit.
3. Write a version that does not call any program.

Compare with the [answer](../answers/README.md#running-system-commands).

## Summary

Prefer a library. If you need another program, pass a list and never a shell, put `--` before the values of other people, or refuse the ones that start with `-`, and set a time limit.

## Navigation

[Guide](../../../README.md) · [Previous: SQL Injection in the Portal](../sql-injection-in-the-portal/README.md) · [Next: Templates from Users](../templates-from-users/README.md)

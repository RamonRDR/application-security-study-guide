# Preparing the Environment

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Install the locked packages and run the portal only on your machine

## Prerequisites

[The Stockgate Portal](../the-stockgate-portal/README.md) and [Python 3.12](https://www.python.org/downloads/) or later. No database server and no container: SQLite comes with Python.

## Concepts

You will work on a copy, in a folder of your own called `my-stockgate`. The folder of the guide stays as it is, so you can always compare.

Two protections are already in this preparation, and both are worth knowing by name:

- **Locked packages.** `requirements/dev.txt` has the exact version of every package and a hash, which is a fingerprint of its content. With `--require-hashes`, pip refuses a file that is different from the one that we tested, even if it has the same name and version.
- **Local address.** A server listens on an address. On `127.0.0.1`, only programs of the same machine reach it. On `0.0.0.0`, it listens on every network of the machine, and the person at the next table in a café may reach it too. Stockgate starts on the first one and also refuses any request that does not come from your machine.

## Examples

Open a terminal in the folder that contains `application-security-study-guide`, not inside it. These commands work in Bash and in PowerShell. If `python` does not exist on your Linux or macOS machine, use `python3` to create the environment:

```bash
cp -r application-security-study-guide/stockgate/0.1 my-stockgate
cp -r application-security-study-guide/stockgate/requirements my-stockgate/
cd my-stockgate
python -m venv .venv
```

Activate the environment. In Bash:

```bash
source .venv/bin/activate
```

In PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install the packages, run the tests and start the portal:

```bash
python -m pip install --require-hashes -r requirements/dev.txt
python -m pytest -q
python -m app
```

The terminal stays busy. Open `http://127.0.0.1:8000` in a browser, go to `/login` and log in as `ana`, with the password `ana-practice`. Ctrl+C in the terminal stops the portal.

## Expected results

The tests pass. The time changes at each run:

```text
....................................                                     [100%]
36 passed in 1.34s
```

Read this result with care. The 36 tests say that the portal does its job, and the portal has 22 flaws. Tests that check only the normal use do not see any of them.

When it starts, the portal shows the address, and it is the local one:

```text
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

Before the login, the first page answers `{"detail":"Log in first"}`. After it, Ana sees two orders, both of Serra Azul. The commands were run on Linux. The project runs the tests and the portal on Windows too, at each change, but the PowerShell activation was not run there.

## Common errors

"No module named app": you are not in the folder `my-stockgate`. "No module named pytest" or "No module named uvicorn": the environment is not active in this terminal. PowerShell refuses to run `Activate.ps1`: allow it for this window only, with `Set-ExecutionPolicy -Scope Process RemoteSigned`. "Address already in use": another copy of the portal is still running. A folder `my-stockgate/0.1`: the folder `my-stockgate` already existed when you copied. Delete it and copy again.

## Safety

Do not change `127.0.0.1` to see the portal on your phone, and do not use a service that gives a public address to a local program. The passwords of the practice are public. Do not type one of yours in the portal: its database keeps passwords in a weak way, on purpose.

## Guided activity

1. With the portal running, find the folder `data` inside `my-stockgate`. Change the phone of Ana in the page "Profile". Stop the portal, start it again and look at the profile. What happened to the change, and to your login?
2. Stop the portal, delete the folder `data` and start again. What is different now?
3. Open `app/main.py` and find the function `is_local`. Which two things does it check? What does the visitor receive when one of them is wrong?

Compare with the [answer](../answers/README.md#preparing-the-environment).

## Summary

A copy of your own, locked packages and a local address: that is the whole laboratory. Delete the folder `data` whenever you want to go back to the start. The passing tests say that the portal works, not that it is safe.

## Navigation

[Guide](../../../README.md) · [Previous: The Stockgate Portal](../the-stockgate-portal/README.md) · [Next: Following a Request](../following-a-request/README.md)

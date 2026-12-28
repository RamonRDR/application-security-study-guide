# Failing Safely

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Make the service refuse, and not allow, when a check cannot be made

## Prerequisites

[Limits on Expensive Work](../limits-on-expensive-work/README.md).

## Concepts

Every defense of this guide is a check, and a check is code that can fail. The database is locked, a key is missing, a name does not resolve, someone wrote `On` in the place of `on`. The question of this lesson is what the visitor receives at that moment.

**Failing open** means that the door opens when the check cannot be made. It is rarely a decision. It comes from an `except` that hides an error, from a `return True` at the end, or from a default value. It is also quiet: the service works well, and nobody notices that it stopped checking. The OWASP Top 10 of 2025 has it in the category [Mishandling of Exceptional Conditions](https://top10.owasp.org/2025/A10_2025-Mishandling_of_Exceptional_Conditions/).

Failing safely has three rules:

- **Start from no.** Only a complete and positive answer opens the door. No role, no key, no date: no.
- **Let the error go up.** An exception ends the request, and what was not saved is lost. The visitor receives a 500 with a reference, and the log has the details.
- **Refuse a wrong setting at the start.** A portal that does not start is seen in one minute. A portal that checks nothing may be seen in one year.

The cost is real: when the check is broken, honest people stay outside too. For a login or a payment, that is the right price. For a decoration of the page, it is not.

## Examples

How does your portal behave? This test breaks one check at a time. Add the import to the others in `tests/test_security.py`:

```python
from app.main import create_app


def broken(*arguments, **options):
    raise OSError("the check cannot be made")


def test_a_check_that_fails_never_opens_the_door(log_in, carrier_notice, monkeypatch):
    ana = log_in("ana")
    notice = carrier_notice({"order": 1, "status": "delivered"})
    monkeypatch.setenv("STOCKGATE_CARRIERS", "https://tracking.example")
    with monkeypatch.context() as change:
        change.setattr("app.sessions.find_person", broken)
        assert ana.get("/orders").status_code == 500
    with monkeypatch.context() as change:
        change.setattr("app.partners.is_new", broken)
        assert ana.post("/webhooks/deliveries", **notice).status_code == 500
    with monkeypatch.context() as change:
        change.setattr(socket, "getaddrinfo", broken)
        assert track(ana, "https://tracking.example/").status_code == 400
    monkeypatch.setenv("STOCKGATE_CARRIER_KEYS", "")
    assert ana.post("/webhooks/deliveries", **notice).status_code == 401
    assert "12000 cents, approved" in ana.get("/orders/1").text


@pytest.mark.parametrize("name, value", [
    ("STOCKGATE_CARRIER_KEYS", "short"), ("STOCKGATE_CARRIERS", "http://tracking.example"),
    ("STOCKGATE_CARRIERS", "tracking.example")])
def test_a_wrong_setting_stops_the_start(portal, monkeypatch, name, value):
    monkeypatch.setenv(name, value)
    with pytest.raises((RuntimeError, ValueError)):
        create_app()
```

Before you run it, write down which statuses you expect. Then see the third rule by hand. In Bash:

```bash
STOCKGATE_CARRIERS=http://tracking.example python -m app
```

In PowerShell, the last line removes the setting again:

```powershell
$env:STOCKGATE_CARRIERS = "http://tracking.example"
python -m app
Remove-Item Env:STOCKGATE_CARRIERS
```

And now the whole module:

```bash
python ../application-security-study-guide/practice/check.py M07
```

## Expected results

This time the tests pass at once. You built these checks in the last lessons so that they start from no, and now a test will notice if someone changes that. The portal does not start with the wrong setting. The last line of the error:

```text
RuntimeError: Each address of STOCKGATE_CARRIERS needs https. Only 127.0.0.1 may use http, for the practice
```

And the checker:

```text
4 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

Only one planted flaw is still open in your portal, `attack-without-a-trace`, and M08 closes it.

## Common errors

`except Exception: pass` around a check: every future error becomes a yes. A default such as `DEBUG = os.environ.get("DEBUG", "on")`: whoever forgets the setting receives the dangerous side. Testing only the good day: all the functions of the activity below pass such a test. Failing safely and telling nobody: the honest people wait outside until someone reads the log.

## Safety

Break the checks only in your tests and in your copy. Turning a check off in a real service "for a minute", to see what happens, opens the door for everyone during that minute.

## Guided activity

1. Copy the folder `application-security-study-guide/practice/m07/failing-safely` to `my-checks`, enter it and run `python try_checks.py`. It calls six functions of `checks.py` on a good day and on a bad one. Repair the ones that open the door, and leave at least one as it is, with your reason. Do not open `fixed.py` yet.
2. In `app/signatures.py`, put `expected and` after `if`, in the line of `not any`, "so that the portal works without a key". Which test catches it? Undo it. Then, in `check_access`, make an `OSError` of `find_person` do only `return`. Do the tests catch this one? Explain what you see, and undo it.
3. Compare your portal with the finished stage. Copy its test and look at the differences:

```bash
cp ../application-security-study-guide/stockgate/0.6/tests/test_integrations.py tests/
python -m pytest -q
git diff --no-index --stat app ../application-security-study-guide/stockgate/0.6/app
```

Compare with the [answer](../answers/README.md#failing-safely).

## Summary

For each check, ask what happens when it cannot be made. Start from no, let the error go up, and refuse to start with a wrong setting. Test the bad day too. Open the door on an error only for something that protects nothing.

## Navigation

[Guide](../../../README.md) · [Previous: Limits on Expensive Work](../limits-on-expensive-work/README.md)

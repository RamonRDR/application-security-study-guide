# Changing a Key in Use

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Replace a key in steps so that no valid request is refused

## Prerequisites

[Checking the Other Side](../checking-the-other-side/README.md). You go back to the folder `my-stockgate`.

## Concepts

The accounting system reads `/feed/orders` with a key, and this key is a line of `app/partners.py`. Everyone who ever read the code has it, and so does every copy, including the backups. And it cannot change without a new version of the portal, so nobody changes it.

The first half of the fix is to take the key out of the code. The portal reads it from a variable of the machine, and without a key there is no feed. A default key "to make it easy" would be the same flaw again.

The second half is to be able to change it. The portal and the accounting system are not updated in the same second. If one changes first, valid requests are refused until the other follows. So the portal accepts two keys for some days:

| Step | The portal accepts | The partner sends |
|---|---|---|
| 1. Before | Old | Old |
| 2. The portal learns the new one | Old and new | Old |
| 3. The partner changes, on any day | Old and new | New |
| 4. The portal forgets the old one | New | New |

The change ends only at step 4. This order is for a planned change. When a stranger has the old key, remove it at once and accept that some valid requests are refused. That is the case of `practice-feed-key`, which was in the code.

## Examples

The proof, in `tests/test_security.py`:

```python
def test_the_key_of_the_code_opens_nothing(visitor):
    assert visitor.get("/feed/orders", headers={"X-Feed-Key": "practice-feed-key"}).status_code == 401


def test_two_keys_while_one_takes_the_place_of_the_other(visitor, monkeypatch):
    old, new = "o" * 32, "n" * 32

    def answers(accepted):
        monkeypatch.setenv("STOCKGATE_FEED_KEYS", accepted)
        return [visitor.get("/feed/orders", headers={"X-Feed-Key": key}).status_code for key in (old, new)]

    assert answers(old) == [200, 401]
    assert answers(f"{old}, {new}") == [200, 200]
    assert answers(new) == [401, 200]
    assert answers("") == [401, 401]
```

Add this to `app/settings.py`, with the two imports at the top:

```python
import hashlib
import hmac

FEED_KEYS = "STOCKGATE_FEED_KEYS"
SHORTEST_KEY = 32


def keys(name: str) -> list[str]:
    """The keys of one variable, separated by commas. There are two only while one takes the place of the other."""
    found = [key.strip() for key in os.environ.get(name, "").split(",") if key.strip()]
    if any(len(key) < SHORTEST_KEY for key in found):
        # The message has the name of the variable, and never its value.
        raise RuntimeError(f"Each key of {name} needs at least {SHORTEST_KEY} characters")
    return found


def is_one_of(sent: str, accepted: list[str]) -> bool:
    """Without a configured key, the answer is always no. The comparison looks at every key until its end."""
    digest = hashlib.sha256(sent.encode()).digest()
    return any([hmac.compare_digest(digest, hashlib.sha256(key.encode()).digest()) for key in accepted])
```

A common `==` may stop at the first different letter, and the time says how much of a guess was right. `hmac.compare_digest` was made not to say it. In `app/partners.py`, delete the comment of the flaw and the line `FEED_KEY`, and change the beginning of `feed`:

```python
from app.settings import FEED_KEYS, is_one_of, keys


@router.get("/feed/orders")
def feed(db: Database, x_feed_key: Annotated[str, Header()] = "") -> list[dict[str, str | int]]:
    """The accounting system of the company reads every order here."""
    if not is_one_of(x_feed_key, keys(FEED_KEYS)):
        raise HTTPException(401, "Wrong key")
    return [dict(row) for row in every_order(db)]
```

In `app/main.py`, a bad setting stops the portal at the start, and not at the first request. Change the import and put the second part after `prepare(app.state.folder)`:

```python
from app.settings import FEED_KEYS, data_folder, keys
```

```python
    # A wrong setting stops the portal at the start, and not at the first request.
    keys(FEED_KEYS)
```

The tests need a key that nobody copied. In `tests/conftest.py`, add the import, the key and the fixture `feed_key`:

```python
import secrets

# Made for each run of the tests, so there is no key to copy.
FEED_KEY = secrets.token_urlsafe(32)


@pytest.fixture
def feed_key() -> str:
    return FEED_KEY
```

In the fixture `portal`, below the other `setenv`:

```python
    monkeypatch.setenv("STOCKGATE_FEED_KEYS", FEED_KEY)
```

The older tests that send `practice-feed-key` and expect the orders now fail, for a good reason. One is `test_the_feed_needs_its_key`, in `tests/test_portal.py`, and you may have another one from M04. In each, add the parameter `feed_key` to the function, and send `{"X-Feed-Key": feed_key}`.

To use the feed, create a key and start the portal in the same terminal. The key does not appear in the history of the commands. In Bash:

```bash
export STOCKGATE_FEED_KEYS="$(python -c "import secrets; print(secrets.token_urlsafe(32))")"
python -m app
```

In PowerShell:

```powershell
$env:STOCKGATE_FEED_KEYS = python -c "import secrets; print(secrets.token_urlsafe(32))"
python -m app
```

## Expected results

Before the fix, the key of the code opens the feed:

```text
E       AssertionError: assert 200 == 401
```

After it, the tests pass, and the checker finds no problem in `key-in-the-code`. With a key that is too short, such as `short-key`, the portal does not start. The last line of the error, without the value:

```text
RuntimeError: Each key of STOCKGATE_FEED_KEYS needs at least 32 characters
```

The commands were run in Bash. The one of PowerShell was not run here.

## Common errors

Putting the key in a file `settings.json` and committing it: it left one file of the code and entered another. Accepting any key when the variable is empty: a forgotten setting opens every order. Starting the portal in another terminal: the variable belongs to the terminal where you wrote it. Stopping at step 3 because "everything works": the old key opens the door for years.

## Safety

A variable is better than the code, and it is not a safe. Programs started by the same person can read it, and an error page that lists the settings shows it. Real services often use a service of secrets, which also records who read each one. Never send a key in a chat or in an email.

## Guided activity

1. A colleague wrote this plan: "Monday, the portal changes to the new key. Tuesday, the accounting system changes. Friday, we delete the old key from our notes." Which requests are refused, and when? Rewrite the plan.
2. Before step 4, how do you know that nobody uses the old key? Decide that the old one is always the first of the list, and make the portal write a warning in the log when it is used while there are two. The log must not have the key. Write the test first, with `caplog`.
3. A week passes without any warning. Is it safe to remove the old key? Name one case in which it is not.

Compare with the [answer](../answers/README.md#changing-a-key-in-use).

## Summary

Keep keys outside the code, refuse everything when there is none, and accept two while a change happens. First the side that checks learns the new key, then the side that sends changes, and at the end the old one stops working. If the old one leaked, skip the wait.

## Navigation

[Guide](../../../README.md) · [Previous: Checking the Other Side](../checking-the-other-side/README.md) · [Next: A Secret in the History](../a-secret-in-the-history/README.md)

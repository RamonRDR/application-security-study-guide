# M06: Answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Hash, Signature or Encryption

1. An example:

- (a) Hash. Did it change by accident? If an attacker can change the backup and the hash together, it is not enough, and an HMAC is better.
- (b) HMAC. Did it come from someone who has our key? Only two sides are involved, and each one trusts the other with the key. A signature also works.
- (c) Encryption. Who may read it? The staff needs the number back, so a hash does not work.
- (d) Signature. Who made it? With an HMAC, thousands of people would need the key, and any of them could sign a false program.
- (e) A fast hash. The portal only compares, and nobody can try 256 random bits.
- (f) A slow hash with a salt. The portal also only compares, but a person chose the text, so it can be guessed. The next lesson does it.

2. To calculate the six digits, the portal needs the secret itself, and a hash does not give it back. With the key in the same database, nothing changes: whoever copies the file copies both. The key must live outside, for example in a setting of the machine or in a service that keeps keys. Then a copy of the database, or of its backup, does not give the secrets.

3. For example: someone who runs commands in the machine of the portal reads the key and the database, and a flaw that makes the portal show the value after opening it needs no key. A good answer names two attacks that reach the running program, and not only the file. It is also right to say the cost: if the key is lost, nobody opens the secrets again. Stockgate does not encrypt this column, because it uses only the standard library. In a real service, it is worth doing.

[Back to the lesson](../choosing-the-right-tool/README.md)

## Upgrading Stored Passwords

1. With our numbers, SHA-256 needs about 3.4 seconds for the list, and that one pass serves the 1000 people, because equal passwords have equal hashes. With scrypt and a salt, it is 10 million times 1000 times 0.159 seconds, about 50 years. A real attacker has many machines, so read it as a comparison and not as a promise. The 1000 common passwords against Ana take less than 3 minutes. The slow hash protects a reasonable password and does not save a very common one. The rule of [Passwords People Can Use](../../m03/passwords-people-can-use/README.md) is still needed.

2. Some people already have the new form, and the number of the file is still the old one. At the next start, `upgrade` begins again and wraps everyone, so the first ones receive a scrypt of a scrypt. Their right password is refused, with no error in the log. The others work. In one transaction, the change of the passwords and the number are saved together, or not at all.

3. One solution. It works because each hash keeps its own numbers, so the old ones are still readable:

```python
def test_more_work_reaches_who_logs_in(portal, log_in, monkeypatch):
    monkeypatch.setattr(passwords, "COST", 5)
    log_in("ana")
    assert stored(portal, "ana").startswith("scrypt$5$")
    assert stored(portal, "bruno").startswith("scrypt$4$")
```

The file of tests needs `from app import passwords` at the top.

[Back to the lesson](../upgrading-stored-passwords/README.md)

## Numbers Nobody Can Guess

1. (a) `secrets`: the code opens a door. (b) `random`, if the quiz has no prize. With a prize, someone gains by knowing the order. (c) `random`, and with a fixed seed the test repeats itself. (d) `secrets`: the name of the link is the only protection. (e) `random`: nobody gains access by guessing the wait. The question is always what someone gains by knowing the value before.

2. An hour has 3.6 million milliseconds, about 22 bits. Our machine tried 3600 values in about 0.04 s, so we expected about 40 s for all. We ran it with a code from the oldest millisecond, and it took 37 s. With the minute known, there are 60 thousand values, about 16 bits, and less than a second. A finer clock only makes the list longer, and a list is still a list.

3. One solution:

```python
import secrets

LETTERS = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"


def invitation_code() -> str:
    return "".join(secrets.choice(LETTERS) for _ in range(8))
```

There are 31 characters, almost 5 bits each, so eight have about 40 bits. That is good for a person who types it, and too little for a form that accepts any number of tries. The form needs a limit, a short life and one use, as in the reset of M03. The database can keep a slow hash of it, because 40 bits can be tried in a stolen copy.

[Back to the lesson](../numbers-nobody-can-guess/README.md)

## Checking the Other Side

1. One solution. With `cafile`, the function does not load the authorities of the machine:

```python
def only_ours(authority):
    return ssl.create_default_context(cafile=authority)


CLIENTS = (default, no_checks, no_name, one_more_authority, only_ours)
```

```text
partner   only_ours           has the key
impostor  only_ours           refused: unable to get local issuer certificate
neighbor  only_ours           refused: IP address mismatch, certificate is not valid for '127.0.0.1'.
```

The three results are the same as those of `one_more_authority`. The difference does not appear in this table: a public authority that makes a mistake cannot deceive this client. It is better for a program that talks only to one internal server. It is worse for one that also calls public sites, because it refuses all of them.

2. An example of answer:

- (a) Call the partner by a known contact and ask for the renewal. If the report cannot wait, send it by another agreed way. Do not turn the check off: today is also a good day for an attacker.
- (b) Receive the file of the authority from the team that keeps it, and load it in the context of this client.
- (c) Call it by the name that is in the certificate, or ask for a certificate that has this address.
- (d) Turn the checks on in a test environment, see which error appears and fix its cause. Nobody would have noticed a problem, because the program was told not to look. Treat the keys that it sent as possibly known, and change them.

A good answer never leaves a check off "for now", and says who has to act.

3. For Python: `verify=False`, `CERT_NONE`, `check_hostname`, `_create_unverified_context`. Outside the code: `curl -k`, `curl --insecure`, `http.sslVerify` in Git, and the variable `NODE_TLS_REJECT_UNAUTHORIZED` of Node.js. A good list also covers the scripts and the settings, and not only the files `.py`.

[Back to the lesson](../checking-the-other-side/README.md)

## Changing a Key in Use

1. From Monday until the change of Tuesday, every request of the accounting system is refused. And deleting the key from the notes changes nothing in the portal. A better plan: on Monday, the portal accepts the old and the new. On Tuesday, or on any later day, the accounting system changes, and the team confirms that it reads the orders. On Friday, if nobody used the old key, the portal accepts only the new one, and the team tests that the old one receives 401.

2. The test:

```python
def test_the_use_of_the_old_key_is_written_without_the_key(visitor, monkeypatch, caplog):
    old, new = "o" * 32, "n" * 32
    monkeypatch.setenv("STOCKGATE_FEED_KEYS", f"{old},{new}")
    visitor.get("/feed/orders", headers={"X-Feed-Key": new})
    assert "old key" not in caplog.text
    visitor.get("/feed/orders", headers={"X-Feed-Key": old})
    assert "old key" in caplog.text and old not in caplog.text
```

And one solution, in `app/partners.py`:

```python
import logging

log = logging.getLogger("stockgate")


@router.get("/feed/orders")
def feed(db: Database, x_feed_key: Annotated[str, Header()] = "") -> list[dict[str, str | int]]:
    """The accounting system of the company reads every order here."""
    accepted = keys(FEED_KEYS)
    if not is_one_of(x_feed_key, accepted):
        raise HTTPException(401, "Wrong key")
    if len(accepted) > 1 and is_one_of(x_feed_key, accepted[:1]):
        log.warning("the feed was read with the old key")
    return [dict(row) for row in every_order(db)]
```

3. Not always. A report that runs once a month did not run in that week. Ask the partner which programs use the key and how often, and wait for the longest interval. A good answer joins the log with the knowledge of who uses the key.

[Back to the lesson](../changing-a-key-in-use/README.md)

## A Secret in the History

1. There are two:

- `practice-only-blue-otter`, the key of the reports. In `send.py`, from `9297f80` until `9b34a39` removed it. In `notes.txt`, from `823dfe2` until today.
- `practice-only-green-heron`, a password of a server. In `try_server.py`, only in the branch `try-new-server`, from `1ee8368` until today.

2. It shows three commits:

```text
9b34a39 Remove the key from the code
1ee8368 Try the new server
9297f80 Send the report of the month
```

It also finds good lines, such as `os.environ["REPORT_KEY"]`, so a person has to read each result. It misses `notes.txt`, where the word is `Key` and not `KEY`, and any secret with another name. Tools made for this know the form of the keys of many services. Module M08 uses tools that read code.

3. The first search, in the original, shows nothing. The other two still find the commit:

```text
1ee8368 Try the new server
1ee8368 Try the new server
 try_server.py | 1 +
 1 file changed, 1 insertion(+)
```

The copy was made before, and nobody can delete it from here. And the original itself still opens the commit by its number, until Git cleans what no branch uses. Deleting is not calling back.

4. An example:

- Tell the person responsible for the service, by the channel of the team for incidents, without the value of the key.
- Create a new key and refuse the old one now. Some reports may fail until the partner changes, and the partner has to know.
- Keep the logs, and look for uses of the old key since `9297f80` from addresses that nobody knows.
- Search every branch for other secrets, and change them too. The password of the server is one.
- Take the key out of `notes.txt`, and leave the decision about the history for Monday, with the team.

A good answer changes the key before any work with Git, keeps the evidence, looks for more than one secret and does not wait for Monday to do the first two things.

[Back to the lesson](../a-secret-in-the-history/README.md)

## Keeping Less Personal Data

1. An example. The times are proposals to discuss with the business:

| Data | What for | Who sees it | Until when |
|---|---|---|---|
| Phone | Call about an order | The person and the whole staff | While the person represents the company |
| Comments | Agree on an order | The company of the order and the staff | As long as the order is kept |
| Documents | Prove the delivery and the payment | The company of the order and the staff | The time that the law or the contract asks |
| Secret of the second factor | Calculate the codes | The person, once | Until it is turned off |

Possible changes: show the phone only to the staff who take care of that supplier, warn people not to write personal data in a comment, or delete a secret that was started and never confirmed, in `new_second_factor`. A good answer has a purpose for each line, a time that some event or date ends, and a change with its reason.

2. One solution. The code expired, and the letter that carried it is still there:

```python
def test_a_letter_stays_for_its_time(portal, visitor, log_in, moving):
    visitor.post("/forgot", data={"name": "ana"})
    moving.time += 29 * 24 * 60 * 60
    log_in("bruno")
    assert count_rows(portal) == [1, 0, 0, 1]
```

3. An example. On that day, delete the sessions, the password, the secret of the second factor, the codes, the letters and the phone, so that nobody enters as Ana and nobody calls a person who left. Keep the orders and their documents, which belong to the companies, and the comments, which explain what was agreed. If the name in the comments is not needed, put "former supplier" in its place.

If you delete only the row in `people`, the tables `sessions`, `reset_codes` and `mail` keep rows that point to nobody. SQLite does not stop this, because the portal does not turn on its check of references. If the person who left had the highest number, the next one receives the same number and reads the old letters. A good answer names data to delete, data to keep with a reason, one thing that breaks, and the copies outside the database.

[Back to the lesson](../keeping-less-personal-data/README.md)

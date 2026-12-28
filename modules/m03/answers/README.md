# M03: Answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Limiting Password Guesses

1. The limit disappears. The code still counts, but the 401 is an error, so the portal throws away the count together with the rest of the request. Each try finds an empty table:

```text
E       assert [401, 401, 401, 401, 401, 401] == [401, 401, 401, 401, 401, 429]
```

2. One solution. With the code of your colleague it fails with `assert 429 == 200`: the attacker closed the door of the owner.

```python
def test_an_attacker_does_not_lock_out_the_owner(portal, visitor):
    attacker = TestClient(portal, base_url="http://127.0.0.1", client=("127.0.0.2", 50000))
    for _ in range(6):
        attacker.post("/login", data={"name": "ana", "password": "wrong"})
    assert visitor.post("/login", data={"name": "ana", "password": "ana-practice"}).status_code == 200
```

3. Five in each 15 minutes is about 20 per hour, and 100 addresses make about 2000. One password against 1000 names is one try for each name, so the limit sees nothing strange. A good answer names a measure and its cost. For example:

- A second and higher limit by address alone, such as 100 tries. An office that shares an address may reach it.
- Refusing known bad passwords when a person chooses one, as in the next lesson. The list needs updates.
- An alert when refused logins grow in the whole portal. Someone has to read it.

[Back to the lesson](../limiting-password-guesses/README.md)

## Passwords People Can Use

1. The program prints:

```text
Tr0ub4dor&3 | The password needs at least 15 characters. A sentence works well
a rainy day in may | None
Password12345678 | This password is one of the first that an attacker tries
abababababababab | This password is one of the first that an attacker tries
ana-stockgate-2026 | This password has only your name, the name of the portal and numbers
stockgate password | None
```

`None` means that nothing is wrong. The first one has every kind of symbol and is refused, because it is short. The third is in the list, whatever its capital letters. The fourth uses only two different characters.

2. `stockgate password`. An attacker of this portal would try it early, and our tiny list does not have it. A real service uses a large list of leaked passwords and adds words of its own context, such as the name of the product. No list is complete, so the limit of the last lesson is still needed.

3. An example: "Use at least 15 characters. A sentence works well, and spaces are welcome. We refuse passwords that are common or that already leaked. You may use a password manager. We will ask you to change it only if we find that it was exposed." A good answer has:

- A larger minimum and a much larger maximum. The limit of 16 blocks sentences and managers.
- No symbol, because it leads to the same tricks.
- No calendar, and a clear reason that does cause a change.
- Pasting allowed. Blocking it punishes who uses a manager, and does not stop any attacker.

[Back to the lesson](../passwords-people-can-use/README.md)

## Session Identifiers

1. The first one: yes, the name and the day are easy to know. The second: yes, a hash hides a value, but anyone can calculate the hash of `carla`. The third: yes, with a loop. A million is a small number for a program, and with many open sessions some guess works much sooner. The fourth: no. There is no better way than trying all the values, and they do not end.

2. One solution:

```python
def test_a_new_login_ends_the_old_session(portal, log_in):
    ana = log_in("ana")
    old = ana.cookies["stockgate_session"]
    ana.post("/login", data={"name": "ana", "password": "ana-practice"})
    assert ana.cookies["stockgate_session"] != old
    assert with_cookie(portal, old).get("/profile").status_code == 401
```

3. The last line fails, with `assert 200 == 401`. The identifier is new, but the old session is still open on the server. If someone had copied it, a new login of Ana would not take that person out.

[Back to the lesson](../session-identifiers/README.md)

## Protecting the Session Cookie

1. (a) `HttpOnly`. (b) `Secure`: the first request may go without encryption, but without the cookie. (c) `SameSite=Lax`, because the form is a POST from another site. M05 adds a second defense. (d) None. The hash of the last lesson helps here. (e) None. The script is inside the portal, so the browser sends the cookie as usual. The fix is in the page, in M05.

2. The password is right, and the next page answers `Log in first`. The browser refused the cookie without any message in the page, because the name starts with `__Host-` and `Secure` is missing. We saw it in Chromium 159: no cookie, and 401. With `STOCKGATE_HTTPS=1`, the same browser accepts it on the local address.

3. A good line, with an invented value:

```text
Set-Cookie: __Host-session=EXAMPLE; Path=/; Secure; HttpOnly; SameSite=Strict
```

`__Host-` requires `Secure`, `Path=/` and no `Domain`. `HttpOnly` closes it to scripts. `Strict` does not send the cookie even when a person follows a link from another site: the bank looks logged out at first, and here that cost is acceptable. For Stockgate, `Lax` is better, because people open orders from links in their email.

[Back to the lesson](../protecting-the-session-cookie/README.md)

## Ending a Session

1. There are 24 requests. The first 23 work, because each one renews `seen`, and the last one arrives exactly 8 hours after the login:

```python
def test_a_busy_session_also_ends(log_in, moving):
    ana = log_in("ana")
    answers = []
    for _ in range(24):
        moving.time += 20 * 60
        answers.append(ana.get("/orders").status_code)
    assert answers == [200] * 23 + [401]
```

2. Ana, in both places. Bruno goes on working, and the test needs to say so: a function that deletes every session of the portal would pass without the last line.

```python
def test_logout_everywhere_ends_only_the_sessions_of_the_person(log_in):
    computer, phone, bruno = log_in("ana"), log_in("ana"), log_in("bruno")
    computer.post("/logout/everywhere")
    assert phone.get("/orders").status_code == 401
    assert bruno.get("/orders").status_code == 200
```

3. She receives 401. A request that ends in an error saves nothing, so the 404 throws away the new value of `seen`, and at the third time 30 minutes have passed since the login. We ran it: 404, 404, 401. The mistake is on the safe side, because a session ends early and none lives longer. It is still good to know, before someone reports that the portal "logs me out for no reason".

[Back to the lesson](../ending-a-session/README.md)

## Safe Password Reset

1. One solution. The third test compares the whole lists, so the limit also has to treat both names in the same way:

```python
def test_the_code_works_once(visitor, log_in):
    code = ask_for_a_code(visitor, log_in("ana"))
    assert change(visitor, code) == 200
    assert change(visitor, code) == 400


def test_a_weak_password_does_not_waste_the_code(visitor, log_in):
    code = ask_for_a_code(visitor, log_in("ana"))
    assert change(visitor, code, "short") == 422
    assert change(visitor, code) == 200


def test_every_name_receives_the_same_answers(visitor):
    for name in ("ana", "nobody"):
        assert [visitor.post("/forgot", data={"name": name}).status_code for _ in range(6)] == [200] * 5 + [429]
```

2. An example of review:

- The different answer tells anyone which emails have an account. That list is useful for guesses and for false messages.
- Six digits are a million values. With any number of tries, a program goes through all of them in the 24 hours.
- The 24 hours also give time to whoever finds the message later.
- Whoever reads the log can change any password that was just requested.
- Entering at once goes around the second factor, if the service has one.
- Keeping the sessions leaves the attacker inside after the person changed the password.

The design also does not say that the code works only once, or that the person is warned. A good answer has five problems or more, and for each one an action of someone, not only "it is insecure".

3. The size of the code does the work. Nobody goes through 256 random bits in 15 minutes, or in any time, so a limit would add nothing against guesses. A code of six digits is easier to type, and pays for it: it needs few tries, a short life and a new code after some mistakes.

[Back to the lesson](../safe-password-reset/README.md)

## A Second Factor

1. (a) It stops: the code is missing. (b) It stops: the step was already used, and `last_step` refuses it. If the attacker is faster than Ana, it passes, and hers is the login that fails. (c) It passes. The code is fresh and right, and the portal cannot see who typed it first. (d) It passes. The login already happened. The time limits and "Log out everywhere" reduce the damage. (e) It stops at the login. The reset changes the password and does not turn off the second factor, so the code is still needed.

2. Nothing: the portal has no recovery, and Ana stays outside. In the practice you delete the folder `data`. A real service needs a way before it offers the second factor. Two examples:

- Recovery codes, shown once when the factor is turned on, random, stored as a hash, each one used once. The attacker would look for them in photos and files, or ask for them in a false page.
- Help from a person of the staff, who confirms the identity by a known channel and leaves a record. The attacker would call and pretend to be Ana in a hurry.

A good answer has two ways that do not depend on the lost phone, and does not choose "turn it off with the password alone", which makes the second factor useless.

3. `test_the_data_of_another_stage_is_refused`. It is not a flaw. The stage writes a number in the database file and refuses to start with old tables, so that nobody forgets to delete the folder `data`. You did it by hand. Copy the idea from `prepare`, in `stockgate/0.3/app/database.py`, or delete the test. If you compare the folders, you will also see two flaws of M00 open in the stage and closed in your portal: the stages fix them in M04.

[Back to the lesson](../a-second-factor/README.md)

## Common Mistakes with JWT

1. One solution, which is also in `fixed.py`, with `ISSUER = "stockgate"` and `AUDIENCE = "prices"` above it. `python try_tokens.py fixed` runs it:

```python
def read_token(token, key, now):
    """Return the claims of a token that this service may trust."""
    try:
        head, body, signature = token.split(".")
        # The code chooses the algorithm. The token only has to agree.
        if json.loads(decode(head))["alg"] != "HS256":
            raise BadToken("another algorithm")
        if not hmac.compare_digest(sign(f"{head}.{body}", key).encode(), signature.encode()):
            raise BadToken("wrong signature")
        claims = json.loads(decode(body))
        if claims["iss"] != ISSUER or claims["aud"] != AUDIENCE:
            raise BadToken("not from the portal or not for this service")
        if claims["exp"] <= now:
            raise BadToken("expired")
    except (ValueError, KeyError, TypeError) as error:
        raise BadToken("not a complete token") from error
    return claims
```

```text
good                          accepted as ana
claims changed after signing  refused: wrong signature
algorithm none, no signature  refused: another algorithm
expired                       refused: expired
without exp                   refused: not a complete token
for another service           refused: not from the portal or not for this service
from another issuer           refused: not from the portal or not for this service
not a token                   refused: not a complete token
```

Your texts may be different. A good solution refuses `none` because it is not `HS256`, and not because it recognizes the word: `None` or `HS1` must fail too. It also requires `exp` instead of checking it only when it is there.

2. The server has nothing to delete, so all four are lost:

- The logout goes back to the flaw of the start: the browser forgets, and a copy works for up to 8 hours.
- "Log out everywhere" and the change of password do not reach the tokens already given.
- The 30 minutes without use need someone to remember the last use, or a new token at each request.

A list of canceled tokens would fix it, with a query at each request. That is a session again, with more parts. The query that your colleague wants to save finds one row by its key.

3. (a) A session: one server, one database, and people who log out. (b) A JWT can be good here: each service checks it alone. Give it a life of a few minutes and one `aud` for each service, and keep the session between the browser and the portal. (c) Neither. It is the code of the reset lesson: random, stored as a hash, with an expiry and one use. A JWT alone cannot know that it was already used.

[Back to the lesson](../mistakes-with-jwt/README.md)

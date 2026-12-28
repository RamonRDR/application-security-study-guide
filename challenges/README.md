# Challenges

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Each challenge starts in a new folder, with a service that has the problem. Run the commands from the folder of the guide, with the environment of your Stockgate active. Read and try the service, change the files, run the checker and only then open the solution. The checker attacks your version and also uses it normally. Your names and your text may be different. Passing the checker does not prove that the service is safe.

## 1. The Price in the Request

**Junior** · **Difficulty:** foundational · 15 minutes

A small shop calculates quotes for its customers. Its page sends the code, the quantity and the price of each product, and someone received a drill for one cent. Start the service with `python -m app`, in the new folder, and send a request to `http://127.0.0.1:8010/quotes`.

At the end:

- The total of `POST /quotes` uses the price of the catalog, whatever the request says. The page of the shop still sends `price`, so a request with this field must be accepted.
- Each line has from 1 to 100 units. Any other quantity receives 422.
- An unknown product still receives 422, and an honest request still receives the same total.

```bash
python practice/exercise.py start m11/the-price-in-the-request ../the-price-in-the-request
```

**Files that change:** `app/main.py`

```bash
python practice/exercise.py check m11/the-price-in-the-request ../the-price-in-the-request
```

**Lessons:** [Abusing a Business Rule](../modules/m04/abusing-a-business-rule/README.md), [Validating at the Border](../modules/m02/validating-at-the-border/README.md)

## 2. The Login That Leaves

**Junior** · **Difficulty:** foundational · 20 minutes

The library Rowan sends a visitor without a session to `/login?next=/books/12`, and after the login the reader goes back to that book. Someone sent an email with a link to the real login of the library. The reader typed the card, and the next page was a copy of the library in another site, which asked for the card again. Start the service with `python -m app`, in the new folder, and open `http://127.0.0.1:8010/loans`. The card of the exercise is `4417`.

At the end:

- `next` never takes the browser to another site, in any form that a browser understands. It arrives in two places: the form that sends `POST /login`, and `GET /login` when the reader already has a session.
- An address of another site is ignored. The login works as usual, and the answer sends the reader to exactly `/loans`.
- Every path of the library still works and does not change, with its query and its fragment. One of them has a complete address inside its query: `/books/12?from=https://example.org/list`.
- The answers keep the status 303, and an unknown card still receives 401.

```bash
python practice/exercise.py start m11/the-login-that-leaves ../the-login-that-leaves
```

**Files that change:** `app/main.py`

```bash
python practice/exercise.py check m11/the-login-that-leaves ../the-login-that-leaves
```

**Lessons:** [Validating at the Border](../modules/m02/validating-at-the-border/README.md), [What the Browser Trusts](../modules/m05/what-the-browser-trusts/README.md)

## 3. The Diary That Knows Passwords

**Junior** · **Difficulty:** foundational · 25 minutes

A gym writes one line for each request in `data/requests.jsonl`, to understand the problems of its app. The file goes to the support company every night. Start the service with `python -m app`, in the new folder, log in as `nadia` with the password `a towel and two weights` in `POST /login`, and read the file.

At the end:

- No password, token or code of an invitation enters the file, in any request: accepted, refused, or with a wrong form. No value of the query, of the headers or of the body enters either.
- Each request still has exactly one line of JSON, with these fields: `method`; `route`, the address as the code declares it, such as `/invitations/{code}`, or null when no address matches; `status`; `person`, the name of the owner of the token, or null; `size`, the bytes of the body.
- A form with a wrong field receives 422, and `problems` has the place of each one, such as `body.password`. In the other lines, `problems` is an empty list.
- The answers of the service do not change, and the refusals are still written.

```bash
python practice/exercise.py start m11/the-diary-that-knows-passwords ../the-diary-that-knows-passwords
```

**Files that change:** `app/diary.py`

```bash
python practice/exercise.py check m11/the-diary-that-knows-passwords ../the-diary-that-knows-passwords
```

**Lessons:** [Events Worth an Alert](../modules/m08/events-worth-an-alert/README.md), [Keeping Less Personal Data](../modules/m06/keeping-less-personal-data/README.md)

## 4. The Sheet That Calculates

**Junior** · **Difficulty:** foundational · 25 minutes

An association has a public form for volunteers, and the office opens the list in a spreadsheet, from `GET /volunteers.csv`. One morning, a cell with the name of a volunteer showed the number 2. Start the service with `python -m app`, in the new folder, send `=1+1` as the `name` in `POST /volunteers`, and read the file.

At the end:

- In the file, a text that begins with `=`, `+`, `-`, `@`, a tab, a carriage return or a line feed has one apostrophe before it, and nothing else changes: `=1+1` becomes `'=1+1`. This is true for `name`, `phone` and `note`.
- A text never begins another cell or another line, even when it has commas, quotes or line breaks. Whoever reads the file as CSV finds the same text again.
- `hours` is a number, and a correction such as `-2` stays a number.
- The form accepts every text that it accepts today, such as a phone that begins with `+44`. `GET /volunteers` shows what the person typed, without the apostrophe.
- The titles of the columns and the headers of the answer stay the same.

```bash
python practice/exercise.py start m11/the-sheet-that-calculates ../the-sheet-that-calculates
```

**Files that change:** `app/sheet.py`

```bash
python practice/exercise.py check m11/the-sheet-that-calculates ../the-sheet-that-calculates
```

**Lessons:** [Data That Becomes Code](../modules/m02/data-that-becomes-code/README.md), [Scripts in a Comment](../modules/m05/scripts-in-a-comment/README.md)

## 5. One Coupon, Two Orders

**Mid-level** · **Difficulty:** intermediate · 30 minutes

A tea shop gave the coupon `WELCOME` to one customer, and two orders have it. Every test of the shop passes. The price of the delivery comes from another company and takes two seconds. Start the service with `python -m app`, in the new folder, and send two `POST /orders` with this coupon from two terminals, less than two seconds apart. The body has `person`, `city` and `coupon`. Then read `GET /orders`.

At the end:

- A coupon is used by one order only, even when several arrive at the same moment. The others receive 409 and are not saved.
- When the delivery has no price, the order receives 503 and the coupon is still valid. The city `Nowhere` causes this.
- No order waits while another one asks for the price of its delivery.
- An unknown or used coupon still receives 409, and the totals do not change.
- `create_app` still receives the folder of the data and the function that asks for the price, in `app/main.py`.

```bash
python practice/exercise.py start m11/one-coupon-two-orders ../one-coupon-two-orders
```

**Files that change:** `app/main.py`

```bash
python practice/exercise.py check m11/one-coupon-two-orders ../one-coupon-two-orders
```

**Lessons:** [Abusing a Business Rule](../modules/m04/abusing-a-business-rule/README.md), [Limiting Password Guesses](../modules/m03/limiting-password-guesses/README.md)

## 6. Half a Login

**Mid-level** · **Difficulty:** intermediate · 35 minutes

A savings bank has a login in two steps. `POST /login` receives `person` and `password` and answers with a `token` and with `next`, which is `code` or `done`. `POST /login/code` receives that token in the header `Authorization: Bearer`, and the code of the phone. A customer says that the money was seen by someone who knew only the password. Start the service with `python -m app`, in the new folder. The codes appear in the terminal. The accounts are `ines` with the password `four boats at noon`, `rui` with `a kite over the hill`, and `otto` with `seven slow trains`, who has no second step.

At the end:

- After the password alone, `/account`, `/movements` and `POST /email` answer 401, and nothing changes.
- The second step accepts only the code that was sent for this login. The page still sends `person` with the code.
- The second step answers with a new token. The one of the first step never opens anything.
- A code works once, and after three wrong codes the login has to begin again: each later try receives 401.
- Whoever has no second step still enters with the password, and two people may log in at the same time.
- `create_app` still receives the function that sends the code.

```bash
python practice/exercise.py start m11/half-a-login ../half-a-login
```

**Files that change:** `app/main.py`

```bash
python practice/exercise.py check m11/half-a-login ../half-a-login
```

**Lessons:** [A Second Factor](../modules/m03/a-second-factor/README.md), [One Place to Decide](../modules/m04/one-place-to-decide/README.md)

## 7. An Address Anyone Can Write

**Mid-level** · **Difficulty:** intermediate · 30 minutes

A petition accepts five signatures in one hour from each address. In one night, it received four thousand from the same machine. In production, the service is behind two machines of the city, which add the address that they saw at the end of the header `X-Forwarded-For`. Start the service with `python -m app`, in the new folder, and ask `GET /address` with a header of your own.

The function `visitor`, in `app/address.py`, keeps its name and its three parameters. At the end:

- When the connection does not come from one of `proxies`, its address is the one of the visitor, and the header is ignored.
- When it comes from one of them, the visitor is the last address of the header that is not in `proxies`. What is before it is ignored.
- The header may arrive in more than one line. All of them are one list, in order.
- When that place has a text that is not an address, or when the header is missing or has only `proxies`, the answer is the address of the connection.
- IPv6 addresses work, each visitor behind the same proxy has a separate limit, and `POST /signatures` still answers 201, or 429 above the limit, until one hour passes.

```bash
python practice/exercise.py start m11/an-address-anyone-can-write ../an-address-anyone-can-write
```

**Files that change:** `app/address.py`

```bash
python practice/exercise.py check m11/an-address-anyone-can-write ../an-address-anyone-can-write
```

**Lessons:** [Limiting Password Guesses](../modules/m03/limiting-password-guesses/README.md), [Trust Boundaries](../modules/m01/trust-boundaries/README.md)

## 8. The Report of Someone Else

**Mid-level** · **Difficulty:** intermediate · 35 minutes

The old system of a music school takes two seconds for each page, so someone added a cache in one afternoon. The next day, Pavel opened the report of the term and read the marks of Lucia. Start the service with `python -m app`, in the new folder. The terminal shows a token for `lucia`, `pavel` and `teacher`, to send in the header `Authorization: Bearer`.

At the end:

- `GET /reports/1` always shows the report of the owner of the token. Without a token it answers 401, and the teacher, who has no report, receives 404, no matter who asked before.
- The answer of a report has `Cache-Control: no-store`.
- A report is calculated once for each student and term, and again only after `POST /marks` writes a mark of that student in that term. The new mark appears at once.
- `GET /calendar?month=2` shows that month. Each month is calculated once for everyone, and keeps the header `public, max-age=60`.
- Only the teacher writes marks. `create_app` still receives the function `calculating`, called once for each calculation with `report` or `calendar`, and the function that shows the tokens.

```bash
python practice/exercise.py start m11/the-report-of-someone-else ../the-report-of-someone-else
```

**Files that change:** `app/main.py`

```bash
python practice/exercise.py check m11/the-report-of-someone-else ../the-report-of-someone-else
```

**Lessons:** [The Order of Someone Else](../modules/m04/the-order-of-someone-else/README.md), [CORS without Holes](../modules/m05/cors-without-holes/README.md)

## 9. One Signature, Two Meanings

**Senior** · **Difficulty:** advanced · 35 minutes

A theater sends gifts and invitations as signed links. The key is secret, the algorithm is HMAC with SHA-256, and the comparison is correct. Even so, a gift of 50 was opened as a gift of 950, and nobody knew the key. Start the service with `python -m app`, in the new folder, and create a gift for `Ada` with the message `For seat 9` and the amount 50 in `POST /gifts`. Look at the link and think of what exactly was signed.

At the end:

- A signature is valid only for the same values, each one in its own field. A letter that moves from one field to the next makes the link invalid, for any character that the fields accept.
- The signature of a gift does not open an invitation, and the other way around. The address that opens them is `/gifts/open` or `/invitations/open`, and a changed link receives 403.
- Every text that is accepted today is still accepted and appears as it was typed, including quotes, line breaks, accents and an empty message.
- The names of the routes, the fields and the parameter `signature` stay the same, and `create_app` still receives the key. Links that were sent before may stop working.

```bash
python practice/exercise.py start m11/one-signature-two-meanings ../one-signature-two-meanings
```

**Files that change:** `app/signing.py`

```bash
python practice/exercise.py check m11/one-signature-two-meanings ../one-signature-two-meanings
```

**Lessons:** [Hash, Signature or Encryption](../modules/m06/choosing-the-right-tool/README.md), [Signed Webhooks](../modules/m07/signed-webhooks/README.md)

## 10. The Export of Yesterday

**Senior** · **Difficulty:** advanced · 40 minutes

A construction company exports the tasks of a project to a file. The person asks with `POST /projects/bridge/exports`, receives an `id`, and the service prepares the file some seconds later. Then `GET /exports/{number}` shows `status`, and `GET /exports/{number}/file` delivers the file. Igor left the project on Monday and downloaded the costs on Tuesday. Start the service with `python -m app`, in the new folder. The terminal shows the tokens of `helena`, `igor` and `sofia`. Helena changes the team with `PUT` and `DELETE` in `/projects/bridge/members/igor`.

Only a manager sees the costs. At the end:

- Only the person who asked for an export sees its status and its file. For anyone else, the answer is 404.
- Who is not in the project now receives 404 in both addresses. The file with costs also answers 404, when the person is not a manager now. Who rises from reader to manager still receives the file.
- The file has the columns of the role at the moment of the preparation. If the person is not in the project at that moment, the status becomes `refused`, there is no file, and the other exports continue. If that person comes back later, the status is still `refused`, and the file answers 409.
- Before the preparation, the status is `waiting` and the file answers 409. After it, the status is `ready`.
- `app.state.prepare` still prepares all the exports that wait, and `create_app` still receives the function that shows the tokens.

```bash
python practice/exercise.py start m11/the-export-of-yesterday ../the-export-of-yesterday
```

**Files that change:** `app/main.py`

```bash
python practice/exercise.py check m11/the-export-of-yesterday ../the-export-of-yesterday
```

**Lessons:** [Separating Companies](../modules/m04/separating-companies/README.md), [One Place to Decide](../modules/m04/one-place-to-decide/README.md)

## 11. Tests That Notice Nothing

**Senior** · **Difficulty:** advanced · 40 minutes

An animal clinic has a service whose rules are right today, and five tests about them that pass. The team will change the service next week and trusts these tests. Here you repair the tests, not the service: change only `tests/test_access.py`, and leave the folder `app` as it is. Run them with `python -m pytest -q`, in the new folder. The person `vera` is a vet, `remo` works at the reception, `inga` is an intern, and `carl` and `dora` are clients with one animal each.

The rules of the clinic:

- Without a valid login, every address answers 401.
- A client sees only their own animals, in `GET /animals` and in `GET /animals/{number}`. The animal of someone else answers 404. Who works in the clinic sees all of them.
- Only a vet writes in `POST /animals/{number}/treatments`, with the field `text`. Another person who may see the animal receives 403, and nothing is saved.

At the end, your tests pass with the service of today. The checker then puts six mistakes in the service, one at a time, and at least one of your tests must fail with each of them. They are mistakes that people really make in these rules, and one of them closes a door to someone who should enter.

```bash
python practice/exercise.py start m11/tests-that-notice-nothing ../tests-that-notice-nothing
```

**Files that change:** `tests/test_access.py`

```bash
python practice/exercise.py check m11/tests-that-notice-nothing ../tests-that-notice-nothing
```

**Lessons:** [Testing Every Role](../modules/m04/testing-every-role/README.md), [Your First Security Test](../modules/m00/your-first-security-test/README.md)

## 12. Many Doors, One Key

**Senior** · **Difficulty:** advanced · 45 minutes

Someone tries one common password against many names, from one address. Each name receives only one try, so no limit by name sees it. The team wrote a rule, and every Monday it accuses the office, where twenty-four people share one address and some of them type badly. Now nobody reads the alerts. In the new folder, run `python rule.py office.jsonl attack.jsonl`: the first file has an honest morning, and the second also has an attack.

Repair `find(events)`, in `rule.py`. Each event has `at`, `event` (`refused` or `accepted`), `who` (null when the name does not exist) and `from`. At the end:

- A refusal does not count when the same name enters from the same address in the next 10 minutes, with the tenth included.
- An address has an alert when at least 6 different names have refusals that count, inside any period of 30 minutes, with both ends included. All the names that do not exist count together as one.
- There is one alert for each address, in the order of the addresses, with `address`, `names` and `entered`. `names` has the names that count in the period with most names, sorted, without the null.
- `entered` has, sorted, who entered from this address since the beginning of that period and had never entered from it before in the log.
- The lines may be out of order. The honest morning has no alert, and the attack has one.

```bash
python practice/exercise.py start m11/many-doors-one-key ../many-doors-one-key
```

**Files that change:** `rule.py`

```bash
python practice/exercise.py check m11/many-doors-one-key ../many-doors-one-key
```

**Lessons:** [Events Worth an Alert](../modules/m08/events-worth-an-alert/README.md), [Limiting Password Guesses](../modules/m03/limiting-password-guesses/README.md)

---

[Guide](../README.md) · [Answers](../challenges/answers/README.md)

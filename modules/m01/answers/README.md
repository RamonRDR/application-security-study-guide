# M01: Answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## What Is Worth Protecting

1. The file has the title, the version and the first section. The version matters: a model describes a system on a date.
2. One possible table, after the two lines of the lesson:

| Asset | Read | Change | Stop |
|---|---|---|---|
| Documents of an order | A competitor reads an invoice or a contract | **Nortefrio follows a false invoice** | The supplier sends the file again |
| Names and phones of people | **Strangers call or deceive Ana, and she did not choose to be exposed** | The staff calls a wrong number | Small |
| Passwords, sessions and reset codes | **Someone acts as another person, so every other line of the table is lost too** | The owner cannot enter | Nobody can log in |
| The portal being available | Does not apply | Does not apply | **Suppliers cannot send documents, and deliveries are late** |
| Truth of the delivery notices | Little | **An order looks delivered and is paid, and nothing arrived** | The staff calls the carrier |

The last two are not in a table of the database: one is a function that has to work, and the other is a belief about the word `delivered`. In the two lines of the lesson, the worst cell is "read" for the prices and "change" for the approval.

3. A good choice is "passwords, sessions and reset codes", because who has them receives everything that the person can do. Another choice is fine when the reason is in the table.

Your table is good when:

- each line names something of the business, and not a machine;
- each cell says who is hurt and how, or says that the loss is small;
- personal data and the portal being available are there;
- no number was invented.

[Back to the lesson](../what-is-worth-protecting/README.md)

## Who Would Attack

1. One possible version:

| Attacker | Wants | Can already do | Gives up when |
|---|---|---|---|
| A former employee | Revenge, or something to offer to the new employer | Log in, if nobody closed the account. Use the key of the feed, which is written in the code and known to everyone who read it | The account and the key change on the day of leaving |
| A curious employee | To know something about a person or a company, without a plan | See every order, every document and every phone, because the work needs it | Someone could ask "why did you open this?" |
| An invaded partner | The attacker wants what the partner can reach | Accounting: read every order with its key. Carrier: change the status of any order | The partner can reach only a little |

Did you look for a page that closes an account? The portal has none. Only someone with access to the database can do it, and that belongs in the model.

2. The second step:

- Helps against the stranger: a password that was guessed is no longer enough.
- Does not help against the supplier or the curious employee. They log in with their own phone.
- Does not stop the former employee, who still has the phone and the key. It helps only if this person knows the password of a colleague.
- Does not touch the partner. A system calls the portal without that page.

It clearly helps against one of five. The improvement can still be a good one, but now the colleague knows what it does not solve.

3. For example: "Someone who can enter the room of the server and take the disk. The company that rents us the machine takes care of the building, and we will review this if we change companies."

A good table has at least one person who is already inside, a "can already do" that you can point to in the portal, and no line that could be about any system in the world.

[Back to the lesson](../who-would-attack/README.md)

## Drawing the Data Flow

1. One possible drawing. The next lessons use these numbers:

```mermaid
flowchart LR
    visitor([Person without a login])
    supplier([Browser of a supplier])
    staff([Browser of the staff])
    accounting([Accounting system])
    carrier([System of the carrier])
    page([Page at the tracking address])
    portal[Portal]
    base[(stockgate.db)]
    files[(documents)]
    visitor -->|F1 name, password, reset code| portal
    supplier -->|F2 cookie, search, comment, price, file| portal
    staff -->|F3 the same, for every company| portal
    accounting -->|F4 key, to read every order| portal
    carrier -->|F5 number and status of an order| portal
    portal -->|F6 request to a typed address| page
    portal <-->|F7 all the tables| base
    portal <-->|F8 files of each order| files
```

The flow of each address:

| Flow | Addresses |
|---|---|
| F1 | `/login`, `/forgot`, `/reset`, `/health` |
| F2 and F3 | `/logout`, `/mail`, `/profile`, `/staff/people` and all of `/orders` |
| F4 | `/feed/orders` |
| F5 | `/webhooks/deliveries` |
| F6 | Begins when a person sends the form to `/orders/{order_id}/tracking` |

2. The file `stockgate.db`, which almost every function reads through `database`, and the folder `documents`, which `order_page` lists and `read_document` opens. The second one is easy to forget, because it is not a database.
3. F6. The function `tracking` opens an address and shows the answer, and the person who fills in the form chooses the address. Keep this flow in mind for the next lesson.

Your drawing is good when it has the two systems, the two stores and the flow that goes out, when each arrow says what travels, and when a colleague can explain the portal by looking at it.

[Back to the lesson](../drawing-the-data-flow/README.md)

## Trust Boundaries

1. One possible table. F6 is in the lesson:

| Flow | Other side, and proof | Comes in | Goes out |
|---|---|---|---|
| F1 | Anyone. None yet: `login` creates the proof here | A name, a password or a code, as many times as they want | "Wrong name or password", or a session |
| F2 | A supplier. The cookie, in `current_person` | Addresses, searches, comments, prices and files, in any form | Pages with data of a company |
| F3 | The staff. The same cookie, and the column `role` | The same as F2 | Data of every company, with texts that suppliers wrote |
| F4 | The accounting system. One key, in `feed` | Only the key | Every order, with its price |
| F5 | Someone who says that they are the carrier. None | The number of any order, and `sent` or `delivered` | "received", also for an order that does not exist |
| F7 | Our file. Whoever can read the folder | Texts that visitors wrote before | Everything, including the stored passwords |
| F8 | Our folder. Whoever can read it | Files that suppliers sent, of any type | The same files, opened by another person |

2. The function `orders` has it: `company = :company` keeps each supplier in its own list. The function `find_order` should have it. It receives `person` and never compares it with the order, and six other functions depend on it.
3. The answer is `200`: a stranger receives a page that describes the entries of the portal, including the feed and the notice of the carrier. It is not a hole by itself, because hiding an address protects nothing. But it was a decision that nobody took. Add it to F1. In a portal used only by browsers and by two partners, the team can switch it off.

A good table says "none" where there is no proof, has something in "goes out" for every line, and does not write "trusted" next to the database.

[Back to the lesson](../trust-boundaries/README.md)

## Finding Threats with STRIDE

One possible list for the three questions together. Yours may have other threats and other numbers. The next lessons use these:

| Number | Flow | Letter | Threat |
|---|---|---|---|
| T1 | F5 | S | Anyone pretends to be the carrier and marks an order as delivered |
| T2 | F1 | S | A stranger tries thousands of passwords until one opens an account |
| T3 | F2 | S | A supplier changes the number of the session in the cookie and acts as another person |
| T4 | F2 | I | A supplier opens the order of a competitor and reads its price and documents |
| T5 | F2 | E | A supplier sends a field `role` with the profile and becomes staff |
| T6 | F2 | E | A supplier writes a comment with a script, and it runs in the browser of an employee with the permissions of that employee |
| T7 | F2 | R | A supplier changes a price and denies it. The portal keeps neither the old price, nor who changed it, nor when |
| T8 | F2 | T | A supplier changes the price of an open order of a competitor, or replaces one of its documents |
| T9 | F2 | D | A supplier sends very large documents until the disk is full, and the portal stops for everyone |
| T10 | F6 | I | A supplier types an internal address, and the portal shows a page that only the server reaches |
| T11 | F6 | D | A supplier asks for many slow pages at the same time, and each one keeps a part of the portal waiting for some seconds |
| T12 | F4 | I | A former employee who kept the key of the feed reads every order |

At F6, S is also possible: the page may pretend to be the carrier, because nothing proves who answered. The example keeps it as a note.

A good list has:

- sentences in which someone does something to an asset, and not only names of techniques;
- at least one threat of a person who is already inside;
- at least one R and one D, which are easy to skip;
- the flow of each threat, so that anyone finds the code.

[Back to the lesson](../finding-threats-with-stride/README.md)

## Ordering by Risk

1. The other nine threats, in one possible order:

| Threat | Impact | Ease | Decision |
|---|---|---|---|
| T3, session of another person | High: acts as anyone who is logged in, including an employee | High: the sessions are 1, 2, 3 | Reduce |
| T4, reads the order of a competitor | High: the price is not a secret anymore, and this cannot be undone | High: a login and one digit in the address | Reduce |
| T8, changes data of a competitor | High: an order is lost or a false document is followed | High: the same as T4 | Reduce, together with T4 |
| T1, false notice | High: someone pays for what did not arrive | High: no login, one request | Reduce |
| T2, many passwords | High: the whole account | Medium: it depends on a weak password, and nothing slows the tries | Reduce |
| T6, script in a comment | High: acts with the permissions of an employee | Medium: the attacker writes a script, and an employee has to open the order | Reduce |
| T12, key of a former employee | High: the prices of every company | Medium: only for who already saw the code | Reduce |
| T10, internal address | High until someone checks: nobody listed what the server reaches | Medium: a login, and finding an address that answers | Avoid or reduce |
| T7, denies a change | Medium: a discussion that nobody can solve | High: it happens without any effort | Reduce |

2. One order: T5, T3, T4. T5 comes before T3, because it gives the role of the staff at any moment, and T3 needs a person who is logged in. T3 comes before T4, because who acts as another person can also change things in their name. A different order is fine if the sentences convince.
3. Reduce: the portal opens only the addresses of the carriers that Nortefrio chose. Avoid: the page of the order shows a common link, and the browser of the person opens it, so the server never goes out. Accept: "we do not know what the server reaches, and we live with it". The third is hard to defend, because nobody knows what is being accepted. The second needs less code and also ends T11. The guide keeps the function because M07 teaches how to reduce this risk.

A good section has a reason in every cell, at least one threat that is not "high", a decision for each line and, for each accepted one, a name and a date.

[Back to the lesson](../ordering-by-risk/README.md)

## Security Requirements

1. One possible version:

- **T1:** who sends a delivery notice without proof of being the carrier receives 401, and the status of the order does not change. The notice of the real carrier still works.
- **T5:** a supplier who sends the profile with a field `role` is still a supplier. The phone and the greeting still change.
- **T7:** when someone changes a price, the portal keeps who, when, the old price and the new one, and the staff can read this.
- **T9:** a supplier who sends a document larger than 5 MB receives 413, and nothing is saved. The 5 MB is a number of this example: ask the people who send the documents.

T9 needs one more sentence, because many small files also fill a disk: a limit of documents for each order.

2. The requirement speaks of the effect, so the test accepts a portal that ignores the field and also one that refuses the form:

```python
@pytest.mark.xfail(strict=True, reason="T5, waits for M04")
def test_a_supplier_does_not_change_its_role(log_in):
    ana = log_in("ana")
    ana.post("/profile", data={"phone": "555-0101", "greeting": "Hello", "role": "staff"})
    assert "ana, Serra Azul, supplier" in ana.get("/profile").text
```

Without the mark, it fails because the page shows `ana, Serra Azul, staff`. With the two marks, the whole suite of `my-stockgate` ends like this:

```text
39 passed, 2 xfailed in 1.40s
```

3. Good names say the rule, so that a red line is already a report:

```text
test_a_notice_without_proof_does_not_change_an_order
test_a_price_change_keeps_who_when_and_the_old_price
test_a_document_that_is_too_large_is_refused_and_not_saved
```

4. It has no action and no answer, so split it into sentences that can be false. For example: "after 5 wrong passwords for the same name from the same address, the next try receives 429, even with the right password". And, for a copied database: "a common password cannot be found quickly from what the database keeps". The second one still needs a number: how many guesses in a second does the team accept? Without it, "quickly" is again a wish.

Your requirements are good when each one has the number of a threat, an answer or an effect that can be false, and the use that must keep working.

[Back to the lesson](../security-requirements/README.md)

## Keeping the Model Alive

1. All three answers are "yes". Entries: the form that invites and the address that receives the link. Store: the invitations that wait. People: a colleague that only the supplier knows, and an email service that carries the link. The biggest change is another one: until today only Nortefrio decided who has an account, and now a supplier decides too.

| Number | Letter | Threat |
|---|---|---|
| T13 | E | A supplier changes the company in the invitation and creates an account inside a competitor |
| T14 | S | Someone guesses the link, or uses one that was forwarded or already used |
| T15 | S | A colleague leaves the supplier, and the account still works. Nortefrio never knew that this person existed |
| T16 | D | A supplier sends thousands of invitations to strangers in the name of Nortefrio |

Requirements: "the account of an invitation belongs to the company of who invited, whatever the form sends" (T13), and "a link that was already used, or that is older than two days, receives 400 and creates no account" (T14). T15 asks for a page that closes accounts, which the portal still does not have. The two days are a choice of this example.

2. This is the result of the example model, T1 to T12, together with the two flaws that you fixed in M00:

| Result | Flaws |
|---|---|
| Yes, 11 | `notice-without-a-signature` (T1), `unlimited-password-guesses` (T2), `predictable-session` (T3), `order-of-another-company` (T4 and T8), `role-changed-by-the-profile` (T5), `script-in-a-comment` (T6), `attack-without-a-trace` (near T7: nothing is recorded), `address-inside-the-network` (T10), `key-in-the-code` (T12), and the two of M00, `staff-page-open-to-suppliers` and `price-changed-after-the-approval` |
| Partly, 6 | `sql-in-the-search` and `file-outside-the-folder` (other ways to T4), `predictable-reset-code`, `session-survives-the-logout` and `cookie-readable-by-scripts` (other ways to act as another person), `page-sent-as-a-document` (another way to T6) |
| No, 5 | `greeting-runs-as-a-template`, `error-with-details`, `form-sent-by-another-site`, `page-inside-another-page`, `fast-password-hash` |

Expect several "partly". The model says that a competitor will want the prices, and it does not say that the search is one of the ways. For that, you need to know how each technique works, and this is what the next modules teach.

3. The questions that were missing in the example:

- **Another site** (two flaws): nobody drew it. The browser of Ana also opens other pages, and one of them can send a form to the portal or show the portal inside itself. The question is "who else speaks through this browser?".
- **The error page:** the I of STRIDE was asked about orders, and not about what goes out when something breaks.
- **The hash of the passwords:** F7 is in the table of the boundaries, but nobody asked the six questions there. "And if someone copies this file?" finds it.
- **The greeting:** it looked like a text. The question is "which program reads this text, and what can the text ask it to do?".

The example also has things that are not in the list: documents that fill the disk (T9), slow pages (T11), an account that nobody can close and the page `/docs` open to strangers. The list has the flaws that we planted, and not all the risks of the portal.

Your comparison is good when each "no" became a question that you can ask next time. The number of "yes" matters little.

[Back to the lesson](../keeping-the-model-alive/README.md)

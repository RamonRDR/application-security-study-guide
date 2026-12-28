# Mid-level Quiz

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Write your answers before you open the page of answers. Compare them exactly: a letter, true or false, or the text.

## Question 1

Any customer of a store could open the invoice of another. After the repair, the attack test passes: the invoice of someone else answers 404. The next day, nobody can open any invoice. Which test was missing?

- **A.** The same attack from many other customers, against many other invoices
- **B.** The owner opens an invoice, receives 200 and finds the right total in it
- **C.** A customer asks for an invoice that does not exist and receives the same 404
- **D.** A visitor without a session asks for an invoice and is sent to the login

## Question 2

A courier marks a parcel as delivered in an application. The customer says that nothing arrived, and the courier says that they never pressed the button. The table keeps only `delivered = 1`. Which change answers this threat?

- **A.** Encrypt the column, so that nobody outside the company can read it
- **B.** Ask the couriers for a second factor at the start of each working day
- **C.** Hide the button when the parcel is not in the route of the courier
- **D.** Keep who marked it, when and from where, in a record that they cannot edit

## Question 3

A form accepts the name of a report, and this expression checks it before the name enters a header and a log. Which of the three names does it accept?

```python
import re

RULE = re.compile(r"^[a-z]{3,20}$")
for name in ("sales", "sales\n", "sales today"):
    print(RULE.match(name) is not None)
```

- **A.** The first and the second, because `$` allows a line break at the end
- **B.** Only the first, because a line break is not one of the letters of the list
- **C.** The first and the third, because `match` looks only at the start of the text
- **D.** The three, because each one has at least three letters in sequence

## Question 4

A football league saves the names of the teams from a form, and a program prints a report every night. Both parts are below. Where is the problem?

```python
# The form, during the day
db.execute("INSERT INTO teams (name) VALUES (?)", (name,))

# The report, at night
for (name,) in db.execute("SELECT name FROM teams").fetchall():
    goals = db.execute(f"SELECT SUM(goals) FROM matches WHERE team = '{name}'").fetchone()[0]
    print(name, goals)
```

- **A.** Nowhere: the parameter of the form already made the name safe
- **B.** In the form: it saves a name without refusing the quotes first
- **C.** In the report: the saved name is still a text that a visitor chose
- **D.** Nowhere: the report runs at night, and no visitor can reach it

## Question 5

In a site, a person with an open session changes the email of the account in one step. The codes for a forgotten password go to this email. Someone finds a session open on a shared computer. Which change limits the damage the most?

- **A.** Show the new email in the profile, so that the owner notices the change
- **B.** Send a code to the new email, and save it only after the code is typed
- **C.** Ask for the password again, and send a warning to the old email
- **D.** Accept only an email with a valid domain that no other account uses

## Question 6

Several teams share one table of notes, and a search should show only the notes of the team. Someone added a condition for the archived notes. Write exactly the line that this program prints.

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE notes (team TEXT, title TEXT, archived INTEGER)")
db.executemany("INSERT INTO notes VALUES (?, ?, ?)", [
    ("red", "plan A", 0), ("red", "party", 0), ("blue", "plan B", 0), ("blue", "salaries", 1)])

query = "SELECT title FROM notes WHERE team = ? AND title LIKE ? OR archived = 1 ORDER BY title"
print(", ".join(row[0] for row in db.execute(query, ("red", "%plan%"))))
```

## Question 7

A page is open at `https://shop.example/cart`. How many of these five addresses have the same origin as the page? Write only the number.

```text
https://shop.example/help?page=2
https://shop.example:443/cart
https://SHOP.example/cart
http://shop.example/cart
https://pay.shop.example/cart
```

## Question 8

A service sends download links with an HMAC, and each link works for 7 days. The team wants to change the key, as it does every year, without breaking the links already sent. Nobody outside knows the old key. Which plan is right?

- **A.** The old key signs for 7 more days, and on the last day the new one replaces it
- **B.** The new key signs from today, and the old one only checks links for 7 more days
- **C.** The two keys sign in turns for 7 days, and then the service forgets the old one
- **D.** The new key signs and checks from today, and people ask for their links again

## Question 9

A shop stores the SHA-256 of each card number of 16 digits. In other columns, it keeps the first six and the last four digits, to show them to the staff. True or false: whoever copies this table cannot find the complete numbers, because nobody can undo a hash.

- True
- False

## Question 10

A service opens only pictures of `photos.example`. Before it opens the address, it makes the check below. Write exactly the line that the program prints.

```python
from urllib.parse import urlsplit

address = "https://photos.example@127.0.0.1/private.png"
if address.startswith("https://photos.example"):
    print(urlsplit(address).hostname)
```

## Question 11

A school system creates the yearly report of a class in 90 seconds, inside the request. It has 10 workers, and each person may make 60 requests per minute. One morning, one teacher presses the button many times and the whole site stops. Which change goes to the cause?

- **A.** Double the number of workers, so that a report never takes the last one
- **B.** Lower the limit to 20 requests per minute for each person of the school
- **C.** Raise the time that the browser waits, so that nobody presses it again
- **D.** Run at most two reports at once, outside the request, and one for each person

## Question 12

An audit finds a flaw in the library that turns uploaded pictures into thumbnails: a prepared picture runs code. Any person with an account uploads pictures. The fix exists only in a new major version, and the change needs two weeks. What do you do?

- **A.** Turn the thumbnails off today, and prepare the update with a date and an owner
- **B.** Leave it as it is for two weeks, because an attacker would need an account
- **C.** Install the new version today, and repair what breaks when people complain
- **D.** Mark the finding as accepted, because no fix exists for the version in use

---

[Guide](../../README.md) · [Answers](../../quizzes/mid/answers/README.md)

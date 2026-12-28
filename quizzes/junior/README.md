# Junior Quiz

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Write your answers before you open the page of answers. Compare them exactly: a letter, true or false, or the text.

## Question 1

A clinic sends each patient a link to the result of an exam. Which sentence describes a flaw, something that the team can remove from the system?

- **A.** A neighbor of a patient wants to know the result of the exam
- **B.** A result that leaks can cost a patient a job or a friendship
- **C.** The page of the link shows the result without asking who opened it
- **D.** Someone will probably try the links of other patients this year

## Question 2

The rule says that a stranger may not read a report. Nobody wrote the protection yet, and this test already passes. What does it prove?

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI()


@app.get("/reports/{number}")
def read_report(number: int):
    return {"number": number, "total": 900}


def test_a_stranger_does_not_read_a_report():
    answer = TestClient(app).get("/report/7")
    assert answer.status_code != 200
```

- **A.** Nothing about the rule, because no function answers at the address that it asks for
- **B.** That the framework refuses visitors without a login until someone allows them
- **C.** That the rule already holds, because every answer except 200 is a refusal
- **D.** That report 7 does not exist, so the test needs the number of a real report

## Question 3

A gym has an application for booking classes. Which sentence is a security requirement that a test can prove false?

- **A.** The function that cancels a booking calls `check_owner` before it changes the data
- **B.** The bookings of the members are protected against any access that is not authorized
- **C.** The page of the bookings follows the best practices of access control of the market
- **D.** A member who cancels the booking of someone else receives 404, and the booking stays

## Question 4

A city shows its public events. The visitor writes the name of the city, and here someone wrote a strange one. Write exactly the line that this program prints.

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE events (name TEXT, city TEXT, public INTEGER)")
db.executemany("INSERT INTO events VALUES (?, ?, ?)", [
    ("Book fair", "Lima", 1), ("Concert", "Lima", 1),
    ("Budget meeting", "Lima", 0), ("Audit", "Quito", 0)])

city = "Nowhere' OR 'a' = 'a"
count = "SELECT COUNT(*) FROM events WHERE public = 1 AND city = "
joined = db.execute(count + f"'{city}'").fetchone()[0]
apart = db.execute(count + "?", (city,)).fetchone()[0]
print(joined, apart)
```

## Question 5

A photo service runs another program with `subprocess.run(["resize", name])`, without a shell. The visitor chooses `name`, and `resize` reads its arguments with the code below. What happens when `name` is `--delete-originals`?

```python
parser = argparse.ArgumentParser(prog="resize")
parser.add_argument("photos", nargs="*")
parser.add_argument("--delete-originals", action="store_true")
options = parser.parse_args()
```

- **A.** The program looks for a photo with this name, because a list keeps it as data
- **B.** The program turns the option on, because it decides what each argument means
- **C.** Python refuses the call, because a text that starts with a hyphen needs quotes
- **D.** The system starts a second command, because the hyphens end the name of the first

## Question 6

A site writes the role of the person in a cookie, in base64, "so that nobody can read or change it". Write exactly the line that this program prints.

```python
import base64

cookie = base64.b64encode(b"user=mia&role=guest")

# Mia changes the cookie in the browser and sends it back.
changed = base64.b64encode(base64.b64decode(cookie).replace(b"guest", b"admin"))

# The server reads the cookie that arrived.
print(base64.b64decode(changed).decode().split("role=")[1])
```

## Question 7

The shop at `https://shop.example` answers a login with this header. The company also has `https://blog.shop.example`, an old system that another team keeps. Who receives the cookie?

```http
Set-Cookie: session=EXAMPLE; Domain=shop.example; Path=/; Secure; HttpOnly
```

- **A.** Only the shop, because `Domain` limits the cookie to exactly this host
- **B.** Only the shop, because `HttpOnly` keeps the cookie away from other systems
- **C.** The shop, and the blog only when a link of the shop leads to it
- **D.** The shop and the blog, because `Domain` also covers the subdomains

## Question 8

In a library, each member ends only their own loans. The function below ends a loan, and `person` comes from the session. Which request shows the check that is missing?

```python
@app.post("/loans/{number}/end")
def end_loan(number: int, person: LoggedIn):
    if person.role != "member":
        raise HTTPException(403)
    loan = find_loan(number)
    if loan is None:
        raise HTTPException(404)
    loan.ended = True
```

- **A.** A member sends the number of a loan of another member
- **B.** A visitor without a session sends the number of any loan
- **C.** A librarian sends the number of a loan of a member
- **D.** A member sends the number of a loan that does not exist

## Question 9

The API of a transport application answers with the whole record of the driver, and the application on the phone shows only the name and the car. True or false: a passenger cannot read the home address of the driver, because no screen shows it.

- True
- False

## Question 10

A restaurant escapes the name of a dish when the form arrives, and the page escapes it again. Write exactly the line that this program prints.

```python
from html import escape

saved = escape("Fish & chips")       # when the form arrives
print(f"<h1>{escape(saved)}</h1>")   # when the page is written
```

## Question 11

A service gives files of a public folder. To keep visitors inside it, a colleague removes `../` from the name. What does this program print?

```python
name = "....//....//config.yaml"
print(name.replace("../", ""))
```

- **A.** `config.yaml`
- **B.** `../../config.yaml`
- **C.** `....//....//config.yaml`
- **D.** `..//..//config.yaml`

## Question 12

A colleague wants to add a small package that an unknown person published last week. The audit tool answers "no known vulnerabilities found". What does this answer say?

- **A.** That the tool read the code of the package and found no dangerous line
- **B.** That the file is the same one that the author published, without any change
- **C.** That nobody registered a flaw of this version in the list that the tool reads
- **D.** That the public index checked the author before it accepted the package

---

[Guide](../../README.md) · [Answers](../../quizzes/junior/answers/README.md)

# Senior Quiz

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Write your answers before you open the page of answers. Compare them exactly: a letter, true or false, or the text.

## Question 1

You have a written permission to test the store of a customer. In a script of the store, you find a key for the control panel of a shipping company, which the permission does not name. What do you do?

- **A.** Log in once to confirm that the key works, and leave without touching anything
- **B.** Write it in the final report, in two weeks, together with the other findings
- **C.** Send the key to the shipping company yourself, because the panel is theirs
- **D.** Leave the key unused, note where it is and call the contact of the permission

## Question 2

A bank wants a function for its support team: "see the application as the customer sees it", with one click and without the password of the customer. Which threat is new, and exists only because of this function?

- **A.** A stranger guesses the password of a customer and reads the balance
- **B.** An employee orders a transfer, and the record says that it was the customer
- **C.** A false message in the name of the bank asks a customer for a password
- **D.** An old copy of the database is left in a place that more people can read

## Question 3

A director signed the acceptance of a risk until December: an internal search tool is slow and easy to stop, and only ten employees reach it. In March, the same tool is opened to all the customers. True or false: the acceptance is still good until December.

- True
- False

## Question 4

A forum reserves the name `admin`. In the second call, the first letter is a wide "a", another character of Unicode that looks almost the same. Write exactly the line that this program prints.

```python
import unicodedata

RESERVED = {"admin"}


def register(name):
    if name.casefold() in RESERVED:
        return "refused"
    return unicodedata.normalize("NFKC", name).casefold()   # the name that is saved


print(register("Admin"), register("\uff41dmin"))
```

## Question 5

Twelve services check a signed token by themselves, and it is valid for 8 hours. A person was dismissed at 9:00 and still opened documents at 15:00. The services should not ask the login server in each request. Which change helps the most?

- **A.** A longer signing key, so that a dismissed person cannot make another token
- **B.** A field with the last working day, so that each service can compare the date
- **C.** Tokens of a few minutes, and a look at the account before each new one
- **D.** An order to the browser, on the dismissal, to delete the token that it keeps

## Question 6

In a system of projects, only the editors of a project change its tasks. The function below moves a task to another project. Which check is missing?

```python
def move_task(person, task, body):
    if person not in task.project.editors:
        raise Refused("You may not change this task")
    task.project = find_project(body["project"])
    task.title = body.get("title", task.title)
```

- **A.** That the person is also an editor of the project that receives the task
- **B.** That the person is the author of the task, and not only an editor
- **C.** That the project of the body has a number that nobody can guess
- **D.** That the title of the task arrives without any character of HTML

## Question 7

A service has one table with its rules. The framework accepts an address with or without the final bar. A visitor with the role `guest` tries three addresses. Write exactly the line that this program prints.

```python
RULES = {"/reports": {"manager"}, "/help": {"guest", "manager"}}


def allowed(role, path):
    rule = RULES.get(path)
    return not rule or role in rule


print(*[path for path in ("/reports", "/reports/", "/salaries") if allowed("guest", path)])
```

## Question 8

A news site allows its own script with a nonce in the policy. To answer faster, the team now keeps the header and the top of the page in a cache for one hour. The comments below are still written at each visit, and one day an escape is forgotten there. What changed with the cache?

- **A.** Nothing, because the nonce is still random and as long as it was before
- **B.** A comment can now bring the right nonce, and its script runs for the others
- **C.** The script of the site stops, because a browser accepts each nonce only once
- **D.** Nothing, because a script inside a comment is refused with or without a nonce

## Question 9

A company turned on the encryption of the disk of its database server. The machine opens the disk by itself when it starts. Which of these cases does this protection stop?

- **A.** A visitor changes a query of the site and reads the table of customers
- **B.** An employee with a login in the database copies the table of customers
- **C.** Someone finds the daily copy that the application sends to an open folder
- **D.** Someone takes home an old disk of the server that went to the trash

## Question 10

A service pays small amounts by itself, and a person approves the large ones. Python also reads `NaN`, "not a number", in a JSON text. Write exactly the line that this program prints.

```python
import json


def decide(body):
    amount = json.loads(body)["amount"]
    if amount > 500:
        return "wait"
    return "pay"


print(decide('{"amount": 900}'), decide('{"amount": NaN}'))
```

## Question 11

A service accepts pictures of up to 5 MB and creates a smaller version. A PNG of 200 KB arrives, with 30000 by 30000 pixels of one color. The process uses all the memory and falls. Which repair goes to the cause?

- **A.** Lower the limit of the file from 5 MB to 1 MB, and refuse with 413
- **B.** Check the first bytes of the file, and accept only a picture that is real
- **C.** Read the width and the height, and refuse before the pixels are opened
- **D.** Restart the process as soon as it falls, so that the others wait little

## Question 12

Today you closed a door that was open for 75 days. The service keeps its logs for 30 days, and they show no strange access. A customer asks: "was my data read?" Which answer is honest and useful?

- **A.** In the last 30 days we saw no access. For the 45 days before, we have no log and cannot say
- **B.** No. We read every line of our logs, and they show that nobody opened the data of any customer
- **C.** Yes. The door was open for 75 days, so we consider that all the data of everyone was read
- **D.** We are still looking at the case, and we will write to you only when we have a final answer

---

[Guide](../../README.md) · [Answers](../../quizzes/senior/answers/README.md)

# Junior Quiz: answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Question 1

**Answer:** C. The page of the link shows the result without asking who opened it

Only this sentence names something of the system that can change: the page can start to ask who is there. The curious neighbor is a threat, and exists even when the page is perfect. The other two speak of how bad and of how likely it is. They help to decide what to fix first, and neither of them says what to fix.

**Lessons:** [What Application Security Is](../../../modules/m00/what-is-application-security/README.md)

## Question 2

**Answer:** A. Nothing about the rule, because no function answers at the address that it asks for

The function answers at `/reports/7`, and the test asks for `/report/7`. No function has this address, so the answer is 404 and the test is green for the wrong reason. With the right address, the stranger receives 200 and the whole report. A test that expects one exact answer, such as 401, would have failed and shown the mistake. FastAPI adds no login by itself, and report 7 exists: this function answers for any number.

**Lessons:** [Your First Security Test](../../../modules/m00/your-first-security-test/README.md)

## Question 3

**Answer:** D. A member who cancels the booking of someone else receives 404, and the booking stays

It says who acts, what they do, what they receive and what must stay true afterwards, so a test can send the request and look at both effects. The sentence with `check_owner` describes a solution: the function may be called and ignored, or disappear next year, and the rule would still be needed. The other two are wishes. Two people would read them and imagine two different systems.

**Lessons:** [Security Requirements](../../../modules/m01/security-requirements/README.md)

## Question 4

**Answer:** `4 0`

In the first query, the quote of the visitor closes the text, and `OR 'a' = 'a'` becomes part of the command. This condition is true for every row, so the count has the four events, also the two that are not public. In the second one, the whole text travels as a value. No city has that name, and the count is zero. Nothing was removed from the text: the difference is only that the database knows where the value begins and ends.

**Lessons:** [SQL Injection in the Portal](../../../modules/m02/sql-injection-in-the-portal/README.md), [Data That Becomes Code](../../../modules/m02/data-that-becomes-code/README.md)

## Question 5

**Answer:** B. The program turns the option on, because it decides what each argument means

The list keeps the shell away, and it does not say to `resize` which argument is a name. By convention, what starts with a hyphen is an option, and `argparse` follows it: the list of photos stays empty and the option is on. A `--` before the name, or refusing names that start with a hyphen, closes this second door. Quotes change nothing here, because no shell reads them, and Python passes the text as it is.

**Lessons:** [Running System Commands](../../../modules/m02/running-system-commands/README.md)

## Question 6

**Answer:** `admin`

Base64 only writes bytes with common letters. Mia reads it back without any key, changes one word and writes it again in the same way, and the server has nothing to compare. An HMAC would show the change, although the role would still be readable. The simplest repair is to keep the role in the database and give the browser only a random session identifier.

**Lessons:** [Hash, Signature or Encryption](../../../modules/m06/choosing-the-right-tool/README.md), [Following a Request](../../../modules/m00/following-a-request/README.md)

## Question 7

**Answer:** D. The shop and the blog, because `Domain` also covers the subdomains

`Domain` opens the cookie to the host and to all its subdomains. Whoever controls the old blog finds the sessions of the shop in its requests. Without `Domain`, only the host that created the cookie receives it. `HttpOnly` hides it from scripts, and says nothing about which servers receive it. `Secure` asks for HTTPS, which the blog also has.

**Lessons:** [Protecting the Session Cookie](../../../modules/m03/protecting-the-session-cookie/README.md)

## Question 8

**Answer:** A. A member sends the number of a loan of another member

The function asks for the role and for the existence of the loan, and never compares the person of the loan with the person of the session. A member with the loan of someone else passes both questions. The visitor stops at the session. The librarian receives 403, because the role is another one, and the number that does not exist receives 404. These three requests end in a refusal and would make you believe that the function is protected.

**Lessons:** [The Order of Someone Else](../../../modules/m04/the-order-of-someone-else/README.md)

## Question 9

**Answer:** False

The address already left the server and arrived at a phone that the passenger controls. Any program can send the same request and read the whole answer. The screen decides what is comfortable to see, and the server decides what is given. The repair is a list of the fields that this answer may have, so a new column of the table does not leave by itself.

**Lessons:** [Fields Nobody Should Send](../../../modules/m04/fields-nobody-should-send/README.md)

## Question 10

**Answer:** `<h1>Fish &amp;amp; chips</h1>`

The first escape changes `&` into `&amp;`, and the second changes the `&` of this result again. The browser undoes only one of the two, so the customer reads `Fish &amp; chips` in the menu. Nothing dangerous runs, and the honest name is spoiled. Save what the person typed and escape once, where the text enters the page. A colleague who removes the escape of the page to repair the menu opens the door to scripts.

**Lessons:** [Scripts in a Comment](../../../modules/m05/scripts-in-a-comment/README.md)

## Question 11

**Answer:** B. `../../config.yaml`

`replace` reads the text once. It takes `../` out of the middle of `....//`, and what stays on the two sides joins and forms another `../`. The cleaning itself built the way out of the folder. Repeating the replacement solves this text and not a complete path, which has no dots. Ask where the final path ends, or look the name up in a table and never use it as a path.

**Lessons:** [Paths That Escape](../../../modules/m07/paths-that-escape/README.md)

## Question 12

**Answer:** C. That nobody registered a flaw of this version in the list that the tool reads

The tool compares a name and a version with a public list. A package of last week is probably not in it, whether it is good, careless or harmful from the first day. The tool does not read the code, and it does not check who the author is. The hash answers another question: whether the file is the same one that you chose. Before you add the package, ask if you need it, who keeps it and what it does when it is installed.

**Lessons:** [Packages You Depend On](../../../modules/m08/packages-you-depend-on/README.md)

---

[Guide](../../../README.md) · [Back to the statements](../../../quizzes/junior/README.md)

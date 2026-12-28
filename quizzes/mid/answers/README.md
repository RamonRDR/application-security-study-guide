# Mid-level Quiz: answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Question 1

**Answer:** B. The owner opens an invoice, receives 200 and finds the right total in it

A function that refuses everyone passes every attack test, so more attacks would also be green: other customers, other numbers and visitors without a session all expect a refusal. Only a test of the normal use fails when the repair closes too much. That is why a repair needs both sides, and why the honest test should also look at the content and not only at the 200.

**Lessons:** [Prove, Fix and Check](../../../modules/m00/prove-fix-and-check/README.md)

## Question 2

**Answer:** D. Keep who marked it, when and from where, in a record that they cannot edit

The problem is the R of STRIDE: someone does something, or does not do it, and later nobody can show what happened. Only a record of the action answers it, and it is worth little if the person can edit it. Encryption is about who reads the table. A second factor makes it harder to enter as the courier, and still leaves no trace of the button. Hiding the button changes the page, and any program can send the request.

**Lessons:** [Finding Threats with STRIDE](../../../modules/m01/finding-threats-with-stride/README.md)

## Question 3

**Answer:** A. The first and the second, because `$` allows a line break at the end

In Python, `$` matches at the end of the text and also just before a line break that ends it. So the second name passes with its line break, and may start a new line in the log. `fullmatch` asks for the whole text and refuses it. The third name stops at the space: `match` begins at the start of the text, and here the expression also asks for its end.

**Lessons:** [Validating at the Border](../../../modules/m02/validating-at-the-border/README.md)

## Question 4

**Answer:** C. In the report: the saved name is still a text that a visitor chose

A parameter does not clean a text. It carries the text to the table exactly as it was typed, and that is correct. At night, the same text is joined to a command, and a quote inside the name becomes SQL. The database is only a place where the text of the visitor waited. A name with a quote is honest, so the form should not refuse it. The report needs a parameter too, and it does not matter that nobody is connected at that hour.

**Lessons:** [SQL Injection in the Portal](../../../modules/m02/sql-injection-in-the-portal/README.md), [Following a Request](../../../modules/m00/following-a-request/README.md)

## Question 5

**Answer:** C. Ask for the password again, and send a warning to the old email

With the new email, the visitor of one session asks for a reset code and becomes the owner of the account. The password again proves more than an open session does, and the message to the old address reaches the real owner in time to react. A code sent to the new address only proves that the new mailbox exists, and it belongs to the attacker. The profile page informs someone who may not open it for months, and a valid domain says nothing about the owner.

**Lessons:** [Safe Password Reset](../../../modules/m03/safe-password-reset/README.md), [Ending a Session](../../../modules/m03/ending-a-session/README.md)

## Question 6

**Answer:** `plan A, salaries`

In SQL, `AND` joins before `OR`. The database reads "notes of the red team with this text" or "any archived note", so the salaries of the blue team leave too. The parameters are right, and there is no injection: the rule of the team is there and does not cover the whole condition. Parentheses around the `OR` repair this query. Writing the rule of the team in one place, outside the text that each person edits, repairs the next one.

**Lessons:** [Separating Companies](../../../modules/m04/separating-companies/README.md)

## Question 7

**Answer:** `3`

The origin is the scheme, the host and the port. The first address changes only the path. The second writes the port that `https` already uses, so nothing changes. The third writes the host in capital letters, and names of hosts do not separate them. The fourth has another scheme, and with it another port. The fifth is another host, although it belongs to the same site. A comparison of texts would find only the first, so compare the three parts after reading the address.

**Lessons:** [What the Browser Trusts](../../../modules/m05/what-the-browser-trusts/README.md)

## Question 8

**Answer:** B. The new key signs from today, and the old one only checks links for 7 more days

Here the service signs and checks, so the two jobs can change on different days. From the first day, no new link depends on the old key, and after 7 days the last link that needs it has expired. If the old key goes on signing, there is always a link that needs it, so the plans that keep signing with it move the same break to a later day. Asking everyone for a new link is right when the key leaked, and here nobody has it.

**Lessons:** [Changing a Key in Use](../../../modules/m06/changing-a-key-in-use/README.md)

## Question 9

**Answer:** False

Nobody undoes the hash, and nobody needs to. Ten of the sixteen digits are in the table, so only six are missing: one million possibilities. A program calculates the SHA-256 of each one and compares, in seconds on a common computer. A hash hides a value only when there are too many values to try. The best answer is not to keep the number: a payment company keeps it and gives the shop a random reference.

**Lessons:** [Hash, Signature or Encryption](../../../modules/m06/choosing-the-right-tool/README.md), [Keeping Less Personal Data](../../../modules/m06/keeping-less-personal-data/README.md)

## Question 10

**Answer:** `127.0.0.1`

In an address, what comes before `@` is a name of a person, and the host comes after it. So the text begins like the good address, and the request goes to the machine of the service itself. The check looked at the letters, and the client looks at the parts. Read the address first, compare the scheme, the host and the port with a short list, and refuse an address that has a name of a person.

**Lessons:** [Addresses from Visitors](../../../modules/m07/addresses-from-visitors/README.md), [A Safe Outgoing Client](../../../modules/m07/a-safe-outgoing-client/README.md)

## Question 11

**Answer:** D. Run at most two reports at once, outside the request, and one for each person

Ten presses are far below the limit of 60, and they occupy the ten workers for a minute and a half. What matters here is how much work runs at the same time, and not how many requests arrive. With few places for this work, the rest of the site keeps its workers, and the second press can receive "it is already being made". More workers move the number from ten to twenty. A smaller limit of requests hurts who only reads pages, and a longer wait in the browser leaves the workers as busy as before.

**Lessons:** [Limits on Expensive Work](../../../modules/m07/limits-on-expensive-work/README.md)

## Question 12

**Answer:** A. Turn the thumbnails off today, and prepare the update with a date and an owner

The flaw has reach, because the library reads what a visitor sends, and the result is the worst one. So the way to it must close today, even if a function rests for two weeks, and the update keeps a date. Waiting with the door open trusts luck. An account is easy to create, so it is not a protection. Installing a major version without reading or testing may break the uploads, and then someone puts the old one back in a hurry.

**Lessons:** [Packages You Depend On](../../../modules/m08/packages-you-depend-on/README.md)

---

[Guide](../../../README.md) · [Back to the statements](../../../quizzes/mid/README.md)

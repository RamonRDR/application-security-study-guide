# Senior Quiz: answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Question 1

**Answer:** D. Leave the key unused, note where it is and call the contact of the permission

The key is already a finding of the store, which published it. The panel belongs to someone else, so even one login is a test without permission, and the owner would see a stranger entering. The contact of the customer can change the key today and speak with its supplier. Two weeks in a drawer leave the key working for the next person who reads the script. Writing to the shipping company without the customer goes around whoever has the contract.

**Lessons:** [Permission and Limits](../../../modules/m00/permission-and-limits/README.md)

## Question 2

**Answer:** B. An employee orders a transfer, and the record says that it was the customer

Until today, an action in an account came from its owner or from a thief with the password. Now there is a third person who acts with the session of the customer, and the record does not separate them. So the model needs new requirements: the function only shows and never changes, each use has a reason, and the record keeps both names. The other three threats are real, and they were in the model before this function.

**Lessons:** [Keeping the Model Alive](../../../modules/m01/keeping-the-model-alive/README.md), [Finding Threats with STRIDE](../../../modules/m01/finding-threats-with-stride/README.md)

## Question 3

**Answer:** False

Someone accepts a risk for the facts that were written next to it. Here the reason was "only ten employees reach it", and in March this stopped being true. The flaw is the same, the ease changed, and nobody signed the new risk. The date is the latest day to look again, and not the only one. That is why the reason is worth more than the level: it says which change opens the question again.

**Lessons:** [Ordering by Risk](../../../modules/m01/ordering-by-risk/README.md)

## Question 4

**Answer:** `refused admin`

The check looks at one text, and the forum saves another. The wide letter is not the common one, so the name is not in the list and passes. After that, `normalize` with `NFKC` changes it into the common letter, and the reserved name is created. The order was wrong: bring the text to its final form first, check exactly that form, and do not change it again. A column with `UNIQUE` on the final form is a second defense.

**Lessons:** [Validating at the Border](../../../modules/m02/validating-at-the-border/README.md)

## Question 5

**Answer:** C. Tokens of a few minutes, and a look at the account before each new one

A signed token repeats what was true when it was made, and nobody can call it back. With a short life, the old truth lasts minutes, and the login server looks at the account each time that it gives another token. The cost is that some minutes remain and that the login server is needed all day. A longer key protects the signature, which was never false here. A date written in advance cannot know the future, and a copy of the token does not obey an order to the browser.

**Lessons:** [Common Mistakes with JWT](../../../modules/m03/mistakes-with-jwt/README.md)

## Question 6

**Answer:** A. That the person is also an editor of the project that receives the task

The action touches two projects, and the function asks about one. The number of the destination comes from the body, so an editor of any small project can put tasks in the project of another team. Whenever a request names two records, each one needs its own question. Asking for the author would refuse honest editors. A random number is harder to guess and still gives no permission. And the title is escaped when a page shows it, not here.

**Lessons:** [Reviewing Access Control](../../../modules/m04/reviewing-access-control/README.md), [The Order of Someone Else](../../../modules/m04/the-order-of-someone-else/README.md)

## Question 7

**Answer:** `/reports/ /salaries`

There is one place to decide, and its default is yes: `not rule` is true for every address that nobody wrote in the table. So the page that someone forgot is open, and so is `/reports/`, the protected page with another spelling. An empty rule should refuse. The table should also use the route that the framework chose, and not the text that the visitor sent. Then a forgotten line is noticed by the first honest person, and not by an attacker.

**Lessons:** [One Place to Decide](../../../modules/m04/one-place-to-decide/README.md), [Failing Safely](../../../modules/m07/failing-safely/README.md)

## Question 8

**Answer:** B. A comment can now bring the right nonce, and its script runs for the others

A nonce works because nobody knows it before the page is written. In the cache, it is random once and then public for an hour: anyone opens the page, copies the value and writes it in a comment, and the browser accepts that script. Its length does not matter when it can be read. Browsers do not remember the nonces of the past, so nothing stops working and nobody receives a warning. Create it in each answer, or allow the script as a file with `script-src 'self'`.

**Lessons:** [Content Security Policy](../../../modules/m05/content-security-policy/README.md)

## Question 9

**Answer:** D. Someone takes home an old disk of the server that went to the trash

The encryption answers "who may read the disk when it is away from the machine?". While the server runs, the database reads clear data and gives it to whoever asks through it: a query that a visitor changed, or an employee with a login. A copy that the application makes is written after the data was opened, so it needs an encryption of its own. The protection is worth having, and it does not replace any of the others.

**Lessons:** [Hash, Signature or Encryption](../../../modules/m06/choosing-the-right-tool/README.md)

## Question 10

**Answer:** `wait pay`

Every comparison of size with `NaN` is false. The function asks "is it too large?", receives a no, and treats this as permission. The rule was written backwards: it lists what stops the payment, so a value that nobody imagined goes through. Ask the positive question, `0 < amount <= 500`, and `NaN` waits together with the negative values. Better still, refuse at the border whatever is not a whole number of cents.

**Lessons:** [Failing Safely](../../../modules/m07/failing-safely/README.md), [Validating at the Border](../../../modules/m02/validating-at-the-border/README.md)

## Question 11

**Answer:** C. Read the width and the height, and refuse before the pixels are opened

The size of the file is what arrives, and the memory depends on what comes out: 900 million pixels, with 4 bytes each, are 3.6 GB. The width and the height are in the first bytes of a PNG, so the service can multiply them and refuse before the expensive part. A limit of 1 MB lets the same picture pass. The file is a real PNG, so its first bytes are right. And restarting quickly gives the attacker a button that stops the service again and again.

**Lessons:** [Archives and Their Contents](../../../modules/m07/archives-and-their-contents/README.md), [Limits on Expensive Work](../../../modules/m07/limits-on-expensive-work/README.md)

## Question 12

**Answer:** A. In the last 30 days we saw no access. For the 45 days before, we have no log and cannot say

It separates what was checked from what nobody can know: 30 days with a log and 45 without. The customer can then decide, for example, to change a password. "Nothing was read" turns the absence of a log into a proof, and falls apart when someone finds a copy of the data. "Everything was read" is also a claim without a proof. Silence until a final answer does not help, because the log of those 45 days will never come back. Before you send it, the person who answers for this in the company reads the text.

**Lessons:** [Responding to an Incident](../../../modules/m08/responding-to-an-incident/README.md), [Events Worth an Alert](../../../modules/m08/events-worth-an-alert/README.md)

---

[Guide](../../../README.md) · [Back to the statements](../../../quizzes/senior/README.md)

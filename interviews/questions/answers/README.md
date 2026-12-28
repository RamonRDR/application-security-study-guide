# Technical Interview Questions: answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Question 1

**What is the difference between validating a text and escaping it? When do you need each one?**

Validating asks if I accept the value. Escaping asks how I write it in a certain place. They happen at two different moments: I validate when the data enters, and I escape when it leaves for another language, such as HTML.

Take a site of recipes. The number of portions must be from 1 to 50, so I refuse anything else at the entrance. The title is free text. `Fish & chips <30 min` is a good title, and if I refuse the signs, I only annoy an honest cook. But if I put it in the page as it is, the browser may read a part of it as a tag. So I accept it, keep it as it was typed, and escape it in the page.

I do not escape when I save, because the same title also goes to an email and to an app, and each one has other rules. If I could keep only one against scripts in a page, it would be the escape.

**Rubric**

- Says that validation decides what enters and escaping decides how it is written.
- Places each one at its moment: entrance and exit.
- Gives a valid text that is still dangerous in one place.
- Explains why escaping when saving is a mistake.

**Lessons:** [Validating at the Border](../../../modules/m02/validating-at-the-border/README.md), [Scripts in a Comment](../../../modules/m05/scripts-in-a-comment/README.md)

## Question 2

**A colleague removes the quotes from every text before using it in SQL. Why do you prefer parameters?**

Because cleaning tries to guess every dangerous text, and a parameter does not need to guess. With a parameter, the query goes to the database with a mark in the place of the value, and the value goes beside it. The database already knows what is command, so no value can change it.

Cleaning fails on both sides. Imagine a clinic that searches by age, with `WHERE age > ` and the text joined after it. There are no quotes in that query, so removing them stops nothing: someone sends `0 OR 1=1` and receives all the rows. And the honest side loses too, because the patient Sean O'Hara becomes another person.

I would also say where parameters end: they replace a value, and never the name of a column or the direction of an order. For those, I choose from a fixed list in the code. Validating the age as a number is still good, but as a rule of the data, and not as the defense.

**Rubric**

- Explains that a parameter sends the value apart from the command.
- Shows an attack that passes the cleaning.
- Shows an honest value that the cleaning breaks.
- Says what a parameter cannot replace and what to do there.

**Lessons:** [SQL Injection in the Portal](../../../modules/m02/sql-injection-in-the-portal/README.md), [Data That Becomes Code](../../../modules/m02/data-that-becomes-code/README.md)

## Question 3

**Explain hashing, encryption and signing to someone who mixes them up. Give one use of each.**

I start from the question that each one answers. Encryption answers "who may read this?". Whoever has the key gets the text back. A signature answers "who wrote this, and did it change?". It hides nothing. A hash answers "is this the same content?". It has no key and no way back.

In a pharmacy app, I would encrypt the backup that goes to another company, because we need to read it again one day. I would sign the prescription that the doctor sends, so that the pharmacy can check who wrote it and that nobody changed the dose. And I would publish the hash of the installer, so that a person can see if the download arrived whole.

Passwords are the special case. The app never needs to read one, so encryption is wrong: a stolen key opens all of them. A common hash is also wrong, because it is fast and an attacker can try millions. I use a slow function made for passwords, with a different salt for each person.

**Rubric**

- Gives the question or the purpose of each tool, not only its name.
- Says which ones need a key and which one can be undone.
- Chooses a fitting use for each one.
- Explains why passwords need a slow hash with a salt.

**Lessons:** [Hash, Signature or Encryption](../../../modules/m06/choosing-the-right-tool/README.md), [Upgrading Stored Passwords](../../../modules/m06/upgrading-stored-passwords/README.md)

## Question 4

**When do you answer 403, and when do you answer 404, to someone who may not see something?**

I ask what the refusal itself tells. A 403 says "this exists, and it is not for you". If the existence is no secret, that is honest and helps the person. If the existence is already information, I answer 404, exactly as for something that does not exist.

In a hospital system, everyone knows that there is a page of the pharmacy. A nurse who opens it without permission receives 403, and knows whom to ask. But a request for the record of a patient of another unit receives 404. With a 403, someone could try the names of neighbors and learn who was ever treated there.

The 404 must be the same in everything: the same text, the same headers, and no error that appears only for a real record. In the log, I write the true reason, so the team can tell a refusal from a wrong address. And before both comes 401: that one is for when I do not know who is asking.

**Rubric**

- Decides by what the existence of the thing reveals.
- Gives one example of each answer.
- Says that the 404 must be equal to the one of something that does not exist.
- Separates both from 401.

**Lessons:** [Functions Hidden by the Menu](../../../modules/m04/functions-hidden-by-the-menu/README.md), [The Order of Someone Else](../../../modules/m04/the-order-of-someone-else/README.md)

## Question 5

**Every route of an API checks the role of the person. Is that enough? Explain with an example.**

It is necessary, and it is only half. The role says what kind of thing a person may do. Ownership says to which record. A check of the role cannot answer the second question, because everyone with the same role receives the same yes.

In a school, the role "teacher" may write grades. If the route checks only that, the teacher of music can change a grade of the class of mathematics, by sending another number of the class. What was missing is the comparison between this teacher and this class.

I put them in two places. The role is checked at the entrance of the route, where one table shows all the rules. The ownership goes in the query, such as "this class, where this teacher works", so the record of someone else is not even found. To test it, I use two people with the same role. With a teacher and a student, the tests are green and the flaw stays. And the identity always comes from the session, never from a field of the request.

**Rubric**

- Says that the role answers "what" and ownership answers "to which record".
- Gives an example with two people of the same role.
- Puts the ownership near the query, and takes the identity from the session.
- Says how to test it.

**Lessons:** [The Order of Someone Else](../../../modules/m04/the-order-of-someone-else/README.md), [Separating Companies](../../../modules/m04/separating-companies/README.md)

## Question 6

**The session cookie has `SameSite=Lax`. Do the forms still need a CSRF token?**

For most applications I keep both, because they answer in different places. `SameSite=Lax` is an instruction to the browser: do not send this cookie with a form that comes from another site. The token is a proof that my server checks: this form came from one of my pages.

Lax leaves some doors. A site is wider than an origin. If the company has a forum at `forum.shop.example` and someone puts a script there, a form from it to `account.shop.example` is of the same site, and the cookie goes. Lax also lets the cookie go when a person follows a link, so a GET that changes something is open. And it depends on the browser.

The token covers the forum, because that page cannot read mine. It does not cover a script inside my own page, which can read the token: that is another flaw. When would I leave it out? In an API that receives a token in a header, and no cookie, the browser adds nothing by itself, so there is no CSRF to stop.

**Rubric**

- Says that one is applied by the browser and the other by the server.
- Gives a case that `SameSite=Lax` lets pass.
- Says that the token does not stop a script inside your own page.
- Names a case in which CSRF does not apply.

**Lessons:** [Forms from Another Site](../../../modules/m05/forms-from-another-site/README.md), [Protecting the Session Cookie](../../../modules/m03/protecting-the-session-cookie/README.md)

## Question 7

**An unexpected error happens in your service. What does the visitor receive, and what do you keep?**

They need different things, so they receive different texts. The visitor needs to know that it failed, if trying again makes sense, and how to ask for help. The team needs the cause.

Suppose that a bus company sells tickets, and the payment breaks. The visitor receives the status 500, a short sentence and a random reference, such as "we could not finish, your card was not charged, reference 7Q2F". The sentence about the card must be true, so I write it only if the code knows it. In the log, with the same reference, I keep the exception, the place in the code, the route and the number of the order.

I never send the text of the exception, because it may show a query, a path of the server or a value of another person. I also do not answer 200 with an apology, because other programs would believe it. And in the log I am careful too: the number of the card does not go there.

**Rubric**

- Separates what the visitor needs from what the team needs.
- Connects the two with a reference that cannot be guessed.
- Says what an error text may reveal.
- Uses the right status, and keeps secrets out of the log too.

**Lessons:** [Errors That Say Too Much](../../../modules/m02/errors-that-say-too-much/README.md), [Events Worth an Alert](../../../modules/m08/events-worth-an-alert/README.md)

## Question 8

**"The whole site uses HTTPS, so the data is safe." What is true in this sentence, and what is missing?**

What is true is about the road. HTTPS hides the content between the browser and the server, notices if someone changes it on the way, and shows that the server really answers for that name. On the network of a hotel, that matters a lot.

What is missing is about the two ends. HTTPS does not know who the person is or what they may see. Think of a site of a condominium, where each neighbor sees the bills. If I change the number of the apartment in the address and see the bill of another one, that request was perfectly encrypted. The same happens with a password that is easy to guess, a script in a comment, and a backup that someone left open.

There is also the inside. Often HTTPS ends at a proxy, and from there the request goes on without it, so I ask where it ends. So my sentence would be: "nobody on the way reads or changes the data", and then I would ask about the rest.

**Rubric**

- Says what HTTPS gives: secrecy, integrity and the identity of the server.
- Gives a flaw that passes inside an encrypted request.
- Asks where the encryption ends.
- Corrects the sentence without calling HTTPS useless.

**Lessons:** [Checking the Other Side](../../../modules/m06/checking-the-other-side/README.md), [Trust Boundaries](../../../modules/m01/trust-boundaries/README.md)

## Question 9

**A new product needs a login. How do you choose between a server session and a JWT?**

I start with one question: how fast must we be able to end a login? With a session, the browser has a random number and the facts stay with me. I delete the row, and it ends now. With a JWT, the facts travel in the token, and any service with the key can check them alone. That is useful, and it also means that nobody asks me again until it expires.

For a site of courses, with pages and one database, I choose the session. The query costs little, and "log out of all devices" is one command.

For an app where six services receive the person, I may use a JWT of five or ten minutes between them, with the algorithm, the issuer, the audience and the date checked. Something with state stays behind it, to renew or refuse. If the team wants a list of canceled tokens consulted at each request, I say that we built a session again, with more parts.

**Rubric**

- Compares where the facts live and who can check them.
- Uses the end of a login as a criterion.
- Decides for a concrete case, and says what would change the decision.
- Names the checks or the costs of a JWT.

**Lessons:** [Common Mistakes with JWT](../../../modules/m03/mistakes-with-jwt/README.md), [Ending a Session](../../../modules/m03/ending-a-session/README.md)

## Question 10

**A chat shows a preview of any link that a person sends, and the server opens the link. What worries you, and what do you do?**

The person chooses the address and my server makes the visit, from inside our network. This is SSRF. A link to an internal panel, or to the address where a cloud keeps the credentials of the machine, would appear as a nice preview.

A list of bad addresses does not solve it. The same place has many spellings, a harmless name can point to an internal number, a good page can redirect, and the answer of the DNS can change between my check and my call. When the destinations are known, I use a short list of allowed ones. A chat cannot do that, because any public site is valid.

So here I put the visitor in a separate place. A small service, in a network that cannot reach anything internal, with no credentials. In it, I resolve the name, accept only public numbers, call the number that I checked, and repeat this at each redirect. I also limit time, size and type, and return only the title and an image.

**Rubric**

- Explains that the server goes where the person cannot.
- Gives two reasons why a list of bad addresses fails.
- Chooses a list of allowed addresses when possible, and says why it is not possible here.
- Isolates the network, and limits redirects, time and size.

**Lessons:** [Addresses from Visitors](../../../modules/m07/addresses-from-visitors/README.md), [A Safe Outgoing Client](../../../modules/m07/a-safe-outgoing-client/README.md)

## Question 11

**What does a Content Security Policy solve, and what does it leave open?**

It is a second defense against scripts that enter a page. The first one is to write each text in the right form for its place. The policy is for the day when someone forgets. It tells the browser which scripts may run, so an inserted one appears in the page and does nothing.

It only works well if it is strict. In a news site, I would use a nonce, new in each answer, on our own scripts. If the policy has `'unsafe-inline'` without a nonce or a hash, the inserted script runs too, and the header is mostly decoration.

It leaves many things open. Inserted text without a script can still lie to the reader, for example with a false notice and a link. And it does nothing on the server: not for injection in SQL, not for permission. The cost is in the old pages and in the scripts of partners, so I begin in the mode that only reports, read what would break, and then turn it on.

**Rubric**

- Presents it as a second defense, after the escape.
- Says what makes a policy weak.
- Gives two things that it does not solve.
- Has a plan to turn it on without breaking the pages.

**Lessons:** [Content Security Policy](../../../modules/m05/content-security-policy/README.md), [Scripts in a Comment](../../../modules/m05/scripts-in-a-comment/README.md)

## Question 12

**How do you limit password guesses without letting an attacker lock people out of their accounts?**

The limit must cost more to the attacker than to the owner. A lock after five wrong passwords does the opposite: anyone who knows my name can close my account every morning.

For a site that sells tickets to concerts, I combine a few counters. By name and address together, a small limit stops one machine against one person, and the owner still enters from home. By address alone, a much higher limit, because a university may share one. By name alone, I do not close the door. I slow the next tries, or ask for one more proof, and I tell the owner. A device that already logged in correctly has its own counter, so the owner almost never notices an attack.

No limit stops someone with a thousand addresses and one try for each name. For that, I look at the total of refusals, refuse the leaked passwords, and offer a second factor. The numbers depend on the public, so I would start by measuring how many times honest people fail.

**Rubric**

- Explains how a lock by name helps the attacker.
- Combines counters, and says what each one stops.
- Names an attack that the limits do not see, and another measure.
- Says that the numbers depend on the case and need a measurement.

**Lessons:** [Limiting Password Guesses](../../../modules/m03/limiting-password-guesses/README.md), [Limits on Expensive Work](../../../modules/m07/limits-on-expensive-work/README.md)

## Question 13

**Which facts do you write in a security log, and which ones do you keep out of it?**

I think of the person who will read it, at night, with one question: what happened to this account? So each event has the time with its zone, the action, who did it, the origin, the object, and if it was accepted or refused. In a bank of blood, that means "account 82 opened the record of donor 510, refused, from this address". I write the permission changes, the exports and the logins, not each page that opens.

I keep out everything that opens a door: passwords, even wrong ones, session tokens, codes, and complete addresses with a token inside. I also keep out what the reader does not need.

The usual leak is a line that copies the whole request "for a while". So I choose the fields, instead of hiding the bad ones.

A log is also a store of personal data. It needs few readers, a date to be deleted, and a copy that the attacked service cannot change. How long depends on the law and on how late we usually notice.

**Rubric**

- Lists the facts that answer who, what, when, from where and the result.
- Keeps secrets out, including wrong passwords and tokens in addresses.
- Chooses fields instead of copying the request.
- Speaks of readers, protection and an end for the log.

**Lessons:** [Events Worth an Alert](../../../modules/m08/events-worth-an-alert/README.md), [Keeping Less Personal Data](../../../modules/m06/keeping-less-personal-data/README.md)

## Question 14

**The code scanner of your project shows zero findings. What do you conclude, and what do you do next?**

I conclude that none of the forms that this tool knows appears in the files that it read. That is good news, and small. First I check that it really ran: which folders, which languages, which rules, and how many lines somebody silenced.

Then I think of what it cannot know. In a system of vacations, an employee may not approve their own request. That is a rule of the company, and the code without it looks perfectly normal. The scanner also does not see a permission that is missing, a step out of order, a wrong setting in production, or a flaw in the way two services trust each other.

So I spend the time of people there. I list the routes and ask of each one who may use it, and on which records. I write tests with two people of the same role. I read the parts that deal with login, money and files. The scanner stays in the pipeline, because it never gets tired of the simple mistakes.

**Rubric**

- Limits the conclusion to the rules and the files of the tool.
- Checks that the tool really ran and what was silenced.
- Gives an example of a rule of the business that it cannot see.
- Says where to use the time of people, and keeps the tool.

**Lessons:** [Tools That Read Code](../../../modules/m08/tools-that-read-code/README.md), [Reviewing Access Control](../../../modules/m04/reviewing-access-control/README.md)

## Question 15

**The front end shows a CORS error, and a colleague wants to accept every origin so that the work can go on. What do you say?**

I first ask what the service has and how it knows the person. CORS does not close a server. It opens to other pages what the browser keeps closed by default, so the question is which pages may read these answers.

If it is a public table of holidays, without a login, `*` is right and I say yes. If it is the service of salaries with a cookie, accepting any origin and also credentials means that any page an employee visits can read the salaries with the session of that employee. The browser refuses `*` together with credentials, and then people write code that copies the `Origin` of the request to the answer. That is the same hole, without the warning.

What I propose takes five minutes: a list with the exact origins, one for production and, only in the setting of development, the local address of the front end. And I would say that this does not protect against forms from other sites, or against programs that are not browsers.

**Rubric**

- Says that CORS opens reading, and does not protect the server.
- Decides by the data and by the use of cookies.
- Recognizes the danger of copying `Origin` to the answer.
- Offers a quick and exact solution for the colleague.

**Lessons:** [CORS without Holes](../../../modules/m05/cors-without-holes/README.md), [What the Browser Trusts](../../../modules/m05/what-the-browser-trusts/README.md)

## Question 16

**How do you make sure that nobody forgets the permission check in the next route of an API with a hundred routes?**

I do not count on memory. I change what happens when someone forgets: a route without a rule must refuse, instead of open.

In a service of rentals, I would put a check before every route, which reads the rule declared for it. Without a rule, the answer is a refusal and a clear message in the log.

Then a test reads the list of routes of the application and compares it with a table of expected answers for each role. A new route without a line makes the test fail, and the review shows the line that someone wrote. This table must come from the rules of the business, not from a copy of what the service answers today.

This covers who may use the route. It does not cover whose record it is. For that, I give the routes only functions that already receive the person, and test with two customers. For a hundred old routes, I would start by informing without refusing, and close group by group.

**Rubric**

- Changes the default, so that forgetting means refusing.
- Has a test that finds a route without a rule.
- Separates the rule of the route from the owner of the record.
- Has a way to reach the old routes without stopping the service.

**Lessons:** [Testing Every Role](../../../modules/m04/testing-every-role/README.md), [One Place to Decide](../../../modules/m04/one-place-to-decide/README.md)

## Question 17

**A package that you use has a critical flaw, but your code never calls the affected part. What do you do?**

"Never calls" is a claim, so I ask for its proof first. I read the notice to know which function is affected and what input it needs. Then I look in our code, and also in the other packages, because one of them may call it for us. For example, a flaw in the reader of TIFF images: we only accept PNG, but does the library choose the reader by our setting or by the content of the file? That difference decides everything, so I try it with a harmless file.

If it is reachable, it is an urgent repair. If it is not, I lower the urgency and do not close the subject. The update enters the normal work of the week, because a small change today is cheaper than a big one on the day when someone starts to use that part. If the update breaks something, I write down why we are not affected, who checked, and a date to look again. A test that fails if TIFF is accepted keeps the reason true.

**Rubric**

- Asks for evidence of the reach, including calls made by other packages.
- Lowers the urgency without closing the subject.
- Records the reason, the owner and a date to look again.
- Weighs the cost of updating now against updating later.

**Lessons:** [Packages You Depend On](../../../modules/m08/packages-you-depend-on/README.md), [A List of Components](../../../modules/m08/a-list-of-components/README.md)

## Question 18

**A stranger writes that they found a serious flaw in your product. How do you lead the next days?**

On the same day, a person answers: thank you, we received it, this is the reference, and we will write again on a certain date. Silence is what turns a helper into a public post.

Then someone technical repeats it in a test environment. Suppose that the report says that the app of a gym shows the plan of any member. If it is true, I measure the reach, look in the logs for others who did the same, and decide by risk if we close the function until the fix. That is separate from the conversation, so the fix does not wait for it.

The person receives the truth at each step: confirmed or not, a date for the fix, a request to wait before publishing, and at the end a test of the fix and the credit, if they want it. If the data of members was seen, the lawyers and the management enter early, because there may be a duty to notify.

And after it, I look for the same flaw in other places.

**Rubric**

- Answers quickly, with respect and with a date.
- Confirms the flaw safely, and looks for past use in the logs.
- Decides the containment by risk, apart from the conversation.
- Agrees on publication and credit, and calls the legal side when data was seen.

**Lessons:** [Receiving a Report](../../../modules/m08/receiving-a-report/README.md), [Permission and Limits](../../../modules/m00/permission-and-limits/README.md)

## Question 19

**When is a second check a good defense in depth, and when is it only the same rule written twice?**

I ask one question: which mistake would make both fail together? If the answer is "the same one", it is a copy. If they fail for different reasons, it is depth.

In a system of invoices, imagine that the route, the service and the query each have an `if` that says which accountant sees which company. Three copies of one idea. When the rule changes, someone updates two, and now there is a difference that nobody can explain.

I would write the rule once, near the data. For depth, I add things of another nature: the user of the database that serves the page cannot delete invoices, the export has a limit of lines, and an alert rings when one account opens two hundred companies. None of them knows the rule of the accountant. They only make its failure smaller or visible.

Each layer also costs reading and maintenance, so I ask what it would have stopped in a real case. For low risk, one good check with a test is enough.

**Rubric**

- Uses independent failure as the criterion.
- Shows how copies of a rule become different with time.
- Gives layers of another nature: less power, limits or alerts.
- Weighs the cost of each layer against the risk.

**Lessons:** [One Place to Decide](../../../modules/m04/one-place-to-decide/README.md), [Content Security Policy](../../../modules/m05/content-security-policy/README.md)

## Question 20

**The service that decides permissions is down. Do the other services refuse everyone or let everyone pass?**

My default is to refuse, and I decide it action by action, together with the business, before that day arrives. A system that opens when the check fails gives the attacker a goal: make the check fail.

But refusing also hurts, and sometimes people. In a hospital, a doctor without the allergies of a patient is a real danger. There I would design an emergency access: reading only, for who already has a valid login, with a reason typed, a strong record and a review on the next day. In the same hospital, changing a dose or exporting a list still waits.

The services can keep the last decision for some minutes. The cost is that a permission removed now still works during that time, so the number must be accepted by someone.

I also check that the refusal is honest: a 503 that says "try again", and not a 403, and an alert that rings at once. Then I turn the service off in a test, because the code that nobody runs is where the door opens.

**Rubric**

- Takes refusal as the default, and explains why.
- Separates actions by the harm of opening and of closing.
- Designs an exception with limits, a record and a review.
- Names the cost of keeping old decisions, and tests the failure.

**Lessons:** [Failing Safely](../../../modules/m07/failing-safely/README.md), [Ordering by Risk](../../../modules/m01/ordering-by-risk/README.md)

## Question 21

**Many customers share one database. Where do you put the separation between them: in the code, in the database or in separate databases?**

I compare them by one accident: a developer forgets the filter of the customer. With the rule in one layer of the code, the accident is harder, but a report written directly in SQL passes beside it. With rows protected by the database, the forgotten filter returns nothing. With separate databases, the query does not even reach the others.

The rule in the database needs the identity of the customer in each connection, and connections are reused, so an identity left from the last request is a new flaw. In PostgreSQL, the owner of the table normally passes over the policies, so the application uses another user. Separate databases multiply migrations, backups and price.

For a product for small shops, I begin with one layer in the code and a test with two customers for each function, and add the protection of the database on the tables that hurt most. For a few large hospitals, with contracts that ask for it, I separate. Backups, caches, search and exports need the same separation.

**Rubric**

- Compares the options by what happens when someone makes a mistake.
- Names a real cost or a trap of each option.
- Chooses for a concrete case, with the risk and the number of customers.
- Remembers the copies outside the database.

**Lessons:** [Separating Companies](../../../modules/m04/separating-companies/README.md), [Testing Every Role](../../../modules/m04/testing-every-role/README.md)

## Question 22

**The director asks how you know that the security of the product is improving. Which measures do you show, and which ones do you refuse?**

I start by saying that no number shows that a product is safe. Numbers show if we react well and if we repeat our mistakes, and that is already worth a page.

I refuse the count of findings as a goal. In my example, a team that sells insurance turned on a new tool and went from 12 to 90. Nothing got worse, we only began to see. If I promise fewer findings, the easy way is to look less.

I show four things. The time from knowing about a serious flaw to having the fix in production. How many serious ones are older than the date that we accepted, with the name of who accepted. Which flaws came back, or appeared again in another place with the same cause. And how much of the critical part, such as login, payment and documents, has a threat model and tests of permission that ran this month.

With each number goes a decision that I need, such as two weeks for the old document service.

**Rubric**

- Says that no number proves that the product is safe.
- Explains how a count of findings can mislead.
- Chooses measures of reaction, repetition and coverage of the critical part.
- Connects each measure to a decision.

**Lessons:** [Security Checks in the Pipeline](../../../modules/m08/security-checks-in-the-pipeline/README.md), [Keeping the Model Alive](../../../modules/m01/keeping-the-model-alive/README.md)

## Question 23

**The product team wants to keep every fact about the customers forever, because it may be useful. How do you discuss it?**

I ask which question they want to answer, because usually the question needs much less than everything. And I bring the other side of the account: what we keep can be copied, asked for by a court, or sent to the wrong person.

In an app of bicycles, they wanted all the routes of each person, forever, to plan new stations. A route shows where someone lives and at what hour the house is empty. For stations, it was enough to keep the count of trips for each area and hour, and the exact route for thirty days, for complaints. Removing the name is not enough here, because the start and the end of the trip point to the person.

So I propose a table: each fact, its purpose, who reads it, and when it ends. The deletion is a job that runs and that we test, and it includes the copies in reports and backups. Some facts must stay, such as invoices, and there I ask the legal team, because it depends on the country.

**Rubric**

- Starts from the question that the data should answer.
- Shows the concrete harm of keeping, and offers less detail or less time.
- Says why removing the name may not be enough.
- Makes the deletion real, with copies, tests and legal exceptions.

**Lessons:** [Keeping Less Personal Data](../../../modules/m06/keeping-less-personal-data/README.md), [What Is Worth Protecting](../../../modules/m01/what-is-worth-protecting/README.md)

## Question 24

**A partner company needs to read data of your customers through an API. What do you decide before you give the first key?**

I treat the partner as someone who may be invaded one day, even if I trust the people. So the question is what an attacker with that key would get, and how fast we could stop it.

Say that a clinic for animals sends vaccine records to an insurer. First, the data: only the animals insured there, only the vaccines, and not the address of the owner. That limit lives on our side, tied to the key. Next, the customer: someone must agree with this sharing, and leaving the insurer must close it.

Then the key itself. One for each partner and each environment, kept by us only as a hash, with a way of having two at the same time, so that the change does not stop the service. We try that change before we need it. Reading only, with a limit of requests and an alert for a strange volume.

And the people: who receives the call at night, on both sides, how soon they tell us about an incident, and what they delete at the end of the contract.

**Rubric**

- Begins from what a stolen key would open.
- Limits the data on our own side, by customer and by field.
- Plans the life of the key: one for each partner, a change without a stop, an end.
- Includes alerts, contacts and what happens at the end of the contract.

**Lessons:** [Changing a Key in Use](../../../modules/m06/changing-a-key-in-use/README.md), [Trust Boundaries](../../../modules/m01/trust-boundaries/README.md)

---

[Guide](../../../README.md) · [Back to the statements](../../../interviews/questions/README.md)

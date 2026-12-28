# Senior Mock Interview: answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Stage 1: Delivering with a known flaw

First I thank them for bringing it today, because I want the next team to do the same. Then I ask for facts, not opinions. How is the link made? If the number is 1, 2, 3, anyone reads every result, and there is no discussion. If it has 256 random bits, the danger is a link that is forwarded, stays in a history or in a log. Does the page work without the download? How much is the fine? How long does the real repair take?

Then I separate the options, because "deliver or not" is almost never the only choice. One: deliver tomorrow without the download, and the hospital receives the file by the way that it uses today. Two: deliver with a small protection that fits in one day, which is to ask for the login in the download, since the page already has one. Three: deliver as it is, with a signature. Four: delay.

I would defend the second if the team can finish it today with two tests, that a stranger is refused and that the right hospital still downloads. If they cannot, I defend the first. An exam that a stranger read cannot be called back, and a fine can be paid. That is the comparison that I would show to the director.

I do not approve the third, and it is also not mine to approve. The risk belongs to who answers for the product and for the data. If that person wants to accept it, I write one page: what can happen, to whom, for how long, what reduces it, who signs and the date when it ends. With health data, whoever answers for privacy reads it too. In my experience, the page changes the conversation, because "in the next sprint" has no owner and a page has one.

I would stay with the team this afternoon. And next week I would ask, without blame, why we found this one day before: probably nobody asked who may open that address when the page was designed.

**Rubric**

- Asks for the facts that change the risk, such as how the link is made
- Finds options between delivering everything and delaying everything
- Takes a position, and compares a loss that can be undone with one that cannot
- Knows who may accept the risk, and asks for a name, a reason and a date
- Thanks the team, and later looks for the cause in the process

## Stage 2: A key in a public repository

I answer in the first minute: "Thank you for telling me at once. It is not solved yet, and we solve it together. Please do not change the repository again for now." If this person is punished, the next key stays hidden.

The file is still in the history, and it was public for three days. I treat the key as known by strangers, without waiting for a proof.

I open an incident with one person who writes the times. Then two questions: what can this key do, and who uses it? Suppose that it sends and also reads results, and that two of our services use it. In a planned change I would accept the two keys for some days. Here I do not, because the old one is in the hands of anyone. I create a new key, put it in the two services and refuse the old one, in this order if it takes minutes. If it takes hours, I refuse the old one first. Hospitals will wait for results, so I speak with the person on duty in the laboratory, and urgent results go by phone.

At the same time, someone copies the logs of the service since Tuesday, before anything deletes them. We look for uses of the key from addresses that are not ours. If a stranger read results, this is a leak of health data. The legal deadlines may already be counting, so the person who answers for privacy joins today, and not on Monday. If the logs show nothing, I say "we saw no use since Tuesday, and our logs have these fields", and not "nobody used it".

After that, we search for others: other files of this repository, its whole history, and our own code, because if a developer had the key at home, it is probably in more places. Only then we discuss the history of the repository. Rewriting it is good hygiene, and no copy comes back.

Next week, the causes. Why did a person have a production key in a personal tool? Probably because the test environment is difficult to use. My actions: a key for each service with only what it needs, short-lived where we can, a test key for the developers, and a search for keys before the code leaves the machine. Each one with an owner and a date.

**Rubric**

- Refuses the key before any work with the history, and explains why this change has no days of waiting
- Asks what the key opens and who depends on it, and takes care of the hospitals
- Keeps the logs, looks for uses since Tuesday and does not turn silence into a proof
- Calls the person who answers for personal data on the same day
- Protects who told, and ends with causes that have an owner and a date

## Stage 3: Read this policy

I read `default` first, because it decides everything that the others do not say. It is `allow`. So the lists of the roles limit nobody: when `reception` writes a result, no line mentions it, and the answer is yes. The role `intern` without any line would be able to do everything tomorrow. This file looks like a policy, and today it is a comment.

Then I read as if the default were already `deny`, to see what is left. `support` reads everything, also the results, and probably needs only the accounts. `billing` reads results, and I would ask why: to send a bill, the name of the exam may be enough. `doctor` reads and writes results, and nothing here says of which patients. A table of roles cannot say it, so I look for that check in the code. `nightly-report` can do anything, its key is shared, so no log tells who used it, and it never expires. The exception has no name of who approved it and no end, and the reason says "temporary".

The order matters, because `deny` tomorrow at 9:00 may stop a laboratory. Today: the team waits with `intern`, or creates it after the change. I put a record in the service that says "with deny, this would be refused", with the role and the action and without data of patients. If the key of the report was shared outside the team, I change it now.

In the next two weeks, which should include the end of a month, I read this record with the people who know the work, and write the lines that are really missing. Not every line that appears is a need: some are the abuse that we are looking for. Then `deny` in the test environment, then in one laboratory that agreed to it, with a quick way back, and then in all.

After that I repair the rest: a key for the report with only what it reads and an end, the exception removed or signed with a date, and `support` with a list. And I add a test with a table written by hand, role by action, that fails when someone changes `default` or creates a role without deciding each line.

While the default is still open, I would close the worst case directly in the code: only `doctor` writes a result.

**Rubric**

- Sees that `default` makes the lists useless, and says what `intern` could do
- Questions the wide reading of `support`, the service with everything and the exception without an end
- Notices that a role does not say of which patient, and looks for this check elsewhere
- Goes to `deny` in steps, watching first and with a way back
- Ends with a test that is independent of the file

## Stage 4: Six teams, six ways to check

Three teams with the same mistake tell me that the problem is not the attention of the people. Our platform makes it easy to forget. So my aim for the 90 days is one sentence: to read a result, a developer has to say for which hospital, and forgetting gives an error and not data.

In the first two weeks I only measure. With one person of each team, I list the addresses that return results, and we write two tests for each one: another hospital receives 404, and the right one receives its data. This gives me the open doors, which the teams repair at once, and also the protection for the change that comes later.

Then I choose the form with the teams, and I bring two options. One is a small shared library that gives results only through an object that knows the hospital. It is easy to test, and a team can still go around it with its own query. The other is a rule in the database itself, for each row. It also covers the forgotten query, but it is harder to understand when something is empty, and the jobs of the night need a way of their own. For 90 days I would begin with the library, and use the rule of the database for the table of results only, if a test in the first month shows that we can operate it.

I would move two teams first: the one with the most traffic and the one that most disagrees with me, because its objections will improve the design. The code of the others stays, with the tests around it. For new code, the pipeline refuses a direct query to the table of results outside the library. For the old one, it keeps a list that can only become smaller.

I leave out: a central service of permissions, which would be a new point that stops everybody, a rewrite of the login, and the other tables. I tell this to the director on the first day, with the reason.

At day 90 I show how many addresses have the two tests, how many go through the common way and which ones do not, with an owner. If it is not finished, at least the doors are tested and the list exists. And someone of each team knows how to keep it, because I should not be the only one.

**Rubric**

- Looks for the cause in the platform, and not in the care of the people
- Finds and closes the open doors first, with tests for both sides
- Compares at least two designs, with the cost of each one
- Says what stays out, and tells it early
- Prevents new cases by default, and shows a result that can be counted

## Stage 5: "Are we getting better?"

I begin with the honest part: "340 does not answer your question. It says how much a tool talks. If we turn a rule on, it goes to 600, and if we silence it, to 100, and in both cases nobody is safer."

Then I say what I believe can be answered: do we close what matters quickly, do we stop repeating the same mistakes, and would we notice an attack? For each one I bring something that we can count.

For the first, the time from the day when we know a flaw with reach until the repair is in use, with the slowest case and not only the average. For the second, the causes of the flaws of the quarter: if the check of the hospital was missing three times last year and none in this one, that is an improvement that I can explain. I add how many addresses have the tests of permission, because it is a fact about our code. For the third, an exercise: twice a year, someone attacks our test environment with permission, without telling the day to the person on duty, and we measure how long until someone looks, and what they do.

I would also show the risks that we accepted, with the name and the date of each one. For a director, this is the most useful page, because the decisions there are theirs.

I am careful with goals. If I promise fewer findings, people will close them without reading. If a team is judged by its number of incidents, it will stop telling them. In the first quarters, the reports may grow because people trust us more, so I say it before it happens.

About the 340: I would take one week with the teams, decide what has reach, turn off the rules that are almost always wrong, and write the reason. After that, a new finding means something.

And I end with what I do not know: "No number proves that we are safe. These show if we are learning, and where the next hour of work is worth more."

**Rubric**

- Explains why the number of findings does not answer the question
- Chooses few measures, and each one answers a question of the director
- Shows the accepted risks, with an owner and a date
- Says how a measure can be cheated or can silence people
- Has a plan for the 340, and does not promise that the system is safe

**Lessons:** [Ordering by Risk](../../../../modules/m01/ordering-by-risk/README.md), [One Place to Decide](../../../../modules/m04/one-place-to-decide/README.md), [Testing Every Role](../../../../modules/m04/testing-every-role/README.md), [Separating Companies](../../../../modules/m04/separating-companies/README.md), [Changing a Key in Use](../../../../modules/m06/changing-a-key-in-use/README.md), [A Secret in the History](../../../../modules/m06/a-secret-in-the-history/README.md), [Failing Safely](../../../../modules/m07/failing-safely/README.md), [Security Checks in the Pipeline](../../../../modules/m08/security-checks-in-the-pipeline/README.md), [Responding to an Incident](../../../../modules/m08/responding-to-an-incident/README.md)

---

[Guide](../../../../README.md) · [Back to the statements](../../../../interviews/mocks/senior/README.md)

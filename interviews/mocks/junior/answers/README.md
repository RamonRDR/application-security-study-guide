# Junior Mock Interview: answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Stage 1: A flaw that you found and fixed

It was in a study project of mine, an application where people who share a house divide the bills. One day I wrote an expense called "Joan d'Arc party" and searched for it, and the page broke. I was curious: why does an apostrophe break a search? With another text, the page showed the expenses of all the houses, also the private notes. For the people, this means that a stranger with an account could read what another family spends on medicine or on rent. It needed only a login and one line of text, so I stopped the other tasks and repaired it.

Before I changed the code, I wrote two tests. The strange text must find nothing, and "Joan d'Arc party" must find one expense. Both failed, and I read each failure to be sure that it was for the right reason. The cause was that the text of the search was joined to the SQL, so the database read a part of it as a command. My first idea was to refuse the apostrophe, but the honest expense has one. So I sent the text as a parameter, apart from the command, and both tests passed.

Then I looked for the same form in the rest of the code, and found another query in the monthly summary. I repaired it in the same way. It was my own copy, on my machine. What I did not check are the places where a text enters a page or a file, and that was my next task.

**Rubric**

- Says who could lose what, in words without technology
- Names the cause, and not only the attack
- Proved the flaw before the repair, with a test that failed for the right reason
- Checked that the normal use still works, and says what was not checked
- Makes clear that the test was on a system where it was allowed

## Stage 2: Read this function

I start with what the visitor chooses: `pet_id` and `file`. `pet_id` is an integer, because the framework checks it. `file` is any text.

The worst problem for me is `os.remove` with this text. With `../../app/main.py`, or with another path that leaves the folder, a client deletes any file that the process can delete. The second is that nobody compares the owner. The query finds the pet and never looks at `person`, so any client deletes photos of the pets of others. The third is the last query: `file` is joined to the SQL, so a quote changes the command, and here the command deletes rows. The fourth is that a GET changes data. A link in an email or an image in another page is enough for the browser of the owner to delete a photo. The last one is the answer, which gives the whole row of the pet, perhaps with notes of the clinic.

I would repair it like this: a POST with the token of the form, and the pet searched with its number and `person.client` together, with 404 when it is not there. Then I look for the photo in the table with parameters, and the name of the file on the disk comes from that row, never from the request. The answer says only that it was deleted.

The query with `pet_id` also uses an f-string. It is not an attack today, because the value is a number, but I would write it with a parameter too. I would write the tests first: another client receives 404 and the photo is still there, and the owner deletes one.

**Rubric**

- Starts from the values that the visitor chooses
- Finds that nobody compares the owner of the pet with the person
- Finds the path and the SQL that `file` can change
- Sees that a GET should not delete, and explains with a link of another page
- Orders the problems with a reason, and does not call the integer an open injection

## Stage 3: "Someone entered my account"

First I listen and write: who is calling, which account, what they saw, at what time, and in which time zone. I call them back on the number that we already have, because the caller may also be the attacker. Then I go to the other developer at once. In my third week I do not decide this alone, and somebody has to lead and write the times.

Before we repair anything, we copy the log and the rows of the account. After that, the smallest action that stops it: end the sessions of this account, cancel the reset codes, and make the clinic choose a new password by a safe way. If somebody is changing appointments right now, we end the sessions first and write down that we did. I would also look if the email or the second factor of the account was changed, because with those the person comes back.

In the log I look for the logins of last night: from which address, after how many refusals, and if the same address appears in other clinics. It can also be a former employee who still knows the password, or a colleague on another shift, so I ask without accusing.

To the clinic I say: "Thank you for calling. We closed the open sessions and we are looking at what happened. Please check the appointments of today with your paper or your phone list, because we do not know yet which ones are right. I call again at 11, also if I have nothing new." I do not say that nothing else was seen, because I do not know it.

**Rubric**

- Calls someone with more experience at once, and knows who leads
- Confirms who is calling by a contact that already existed
- Keeps a copy of the log before the changes, or explains why the containment came first
- Ends the sessions, and not only the password
- Promises the clinic a time for the next news, and nothing that is not known

## Stage 4: "The page already checks it"

I would say that the check in the page is good, and I would keep it: the person sees the mistake while typing. But the page runs on the computer of the visitor. Any program can send the request without it, and so can an old version of the page or our own application for the phone. The server is the only place that sees every request.

I would show it instead of discussing it. I run the system on my machine and send a weight of 0 and one of 5000 with the test client. If both are saved, nobody needs to believe me.

Before I write the rule, I have a question for the clinic: is 1 to 100 right? A bird weighs less than 100 grams, and a horse 500 kilos. A wrong limit makes people type a false weight to be able to go on, and here this is dangerous. Maybe the limit depends on the species.

My tests: a normal weight is saved and appears in the page. The two limits are accepted. A little below, a little above, a negative number, an empty field and a text receive 422, and the old weight is still in the table. I also want the rule in one place with a name, because the form for a new pet and the one for a visit both use it. This does not prove that the weight is true. For the dose, the doctor should still confirm it.

**Rubric**

- Explains that the page runs on the side of the visitor, and still keeps its check
- Proposes to show it with a request, with respect for the colleague
- Has tests for good values, for the limits and for bad values
- Checks that a refused value does not change the data
- Asks the business if the limits are right

**Lessons:** [Prove, Fix and Check](../../../../modules/m00/prove-fix-and-check/README.md), [Your First Security Test](../../../../modules/m00/your-first-security-test/README.md), [SQL Injection in the Portal](../../../../modules/m02/sql-injection-in-the-portal/README.md), [Validating at the Border](../../../../modules/m02/validating-at-the-border/README.md), [Ending a Session](../../../../modules/m03/ending-a-session/README.md), [The Order of Someone Else](../../../../modules/m04/the-order-of-someone-else/README.md), [Forms from Another Site](../../../../modules/m05/forms-from-another-site/README.md), [Paths That Escape](../../../../modules/m07/paths-that-escape/README.md), [Events Worth an Alert](../../../../modules/m08/events-worth-an-alert/README.md)

---

[Guide](../../../../README.md) · [Back to the statements](../../../../interviews/mocks/junior/README.md)

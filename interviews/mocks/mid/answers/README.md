# Mid-level Mock Interview: answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Stage 1: Threat model on the whiteboard

Two questions first: do the videos show students, and are some of them children? I assume yes to both, and this changes everything, because the asset is then the image and the voice of people, and not the class.

I draw three persons outside: the teacher with a login, the student with only a link, and anyone who receives that link from someone else. Inside there are our service, a table of links and the place where the videos are. The boundary that interests me is the link, because there it is the only proof.

Then I ask the six questions there. Someone guesses a link. Someone forwards it to a group, and this will happen. A teacher shares the video of another school by changing a number in the request. A student keeps the file after the link ended. Someone opens the same video a thousand times, and we pay for the traffic. A school asks who saw it, and we have no record.

My first three are the video of another school, the forwarded link and the link that nobody can cancel. The first needs only a login and hits every school. The second is probable, and we cannot prevent it completely, so I say it to the schools instead of hiding it.

My requirements: a teacher who asks for a link of a video of another school receives 404, and no link is created. A link has 256 random bits, only its hash is stored, and it ends in 7 days, a number for the school to decide. The teacher cancels a link, and the next request to open it is refused. The page does not appear in search engines and does not send its address to other sites. And the normal use: a student with a good link sees the video without an account.

What I accept, with the signature of the product owner: a person who can see a video can record the screen. For classes with children, I would propose accounts in place of links.

**Rubric**

- Asks who appears in the videos, and names the asset before the attacks
- Draws the persons, the stores and the boundary where the link is the only proof
- Writes threats with someone, an action and a loss, also from a teacher with a login
- Orders them with a reason, and says which one stays and who accepts it
- Has requirements that a test can prove false, one of them for the normal use

## Stage 2: Review this diff

I begin with the tests, because green means little when a test left. The one that disappeared said that a member does not refund the booking of someone else. And the first change explains it: `find_own_booking` became a search by number only. Any member can now refund any booking. This blocks.

The second that blocks is the amount. It comes from the body, and nobody compares it with what was paid. The bank may refuse a larger value, but the rule is ours: from 1 cent to what was paid minus what already came back. With partial refunds, the column `refunded` with 0 or 1 is also not enough, because after 10 of 80 nobody can return the rest. The design needs a table with each refund.

Third, `verify=False`. The error said that the client does not trust the certificate of the new server, and this line accepts any server in the middle, which can read the payment and answer "done". I would ask the bank which authority signed it and load that one.

Fourth, the `except`. When the bank does not answer, we write a line in the log and mark the booking as refunded, so the customer never gets the money. An answer 400 or 500 is not an exception either, and nobody looks at the status. And after a timeout, we do not know if the bank did it. I would record the refund as pending, send an identifier that does not change so that the bank does not pay twice, and confirm later.

Fifth, two requests together both read `refunded` as 0. The change should decide: update only while it is still possible, look at the number of rows, and only then call the bank.

As suggestions: a booking that does not exist now ends in an error 500, and this pull request has two subjects that I would separate. I would write all this with a short test for the first two points, and offer to sit together, because the certificate error was a real problem and my colleague needs a way out today.

**Rubric**

- Notices the test that was removed, and connects it with the lost check of the owner
- Says that the server must compare the amount with what was paid and already returned
- Refuses `verify=False`, and gives the colleague another way
- Sees that a failed call is saved as a refund, and speaks of two requests together
- Separates what blocks from what is a suggestion, with a respectful text

## Stage 3: The site that stops at nine

I would tell the director: "From what we see, it is not an attack. It is our own report, opened by twenty honest people at the same minute. But it shows that one person with a login could stop the service on any day, so we treat it as a security problem too."

The numbers agree. Eight reports occupy the eight workers for 40 seconds. Twenty reports need three rounds, so for two minutes nobody else gets a worker. Then people press the button again, and each press puts one more report in the line. This would explain five minutes. I would confirm it before I change anything, with the time and the address of each request of that morning.

This week I would do the small thing: at most two reports at the same time, and whoever arrives later receives 503 with `Retry-After` and a clear sentence. The login has workers again. The cost is that a coordinator waits, so I warn the schools before.

Then the cause. The report of a closed month does not change, so it can be calculated once, during the night, and kept for each school. The request only delivers a file that is ready, after it asks if this person belongs to that school. If it has to run on demand, it goes to a line outside the request, one for each person, and a second press shows the one that is running.

I would not begin with more workers, because it only moves the number. And a limit of requests for each address does not see this, since each person sent one or two.

To know that it worked, I measure the time of the login on the next first day, while a test asks for twenty reports in our test environment before that. I would also add an alert for when all the workers are busy for more than some seconds.

**Rubric**

- Uses the numbers to explain why the others have no worker
- Answers the director in a simple way, and says that one person could cause the same
- Has a small action for now, with its cost, and another one for the cause
- Explains why more workers or a limit by address do not solve it
- Says how to confirm the idea and how to measure the result

## Stage 4: Where every player is

I would start with what they need, because the discount is a good idea: tell people who are near a court that is empty now. For that, we need to know where a person is today, more or less, and only if they want it. We do not need where they were in March.

Then I explain the cost in one example. With a point every minute, anyone who reads this table knows where a person sleeps, works and goes to the doctor. If someone copies our database, today we lose bookings. With this table, we lose the life of our customers. A curious employee is also enough. No encryption changes that completely, because our own application has to read it.

I would propose another form. The person chooses to receive the offers. The phone compares its place with the list of courts that are empty, which the server sends to everyone in the city, and the location never reaches us. If this does not work on some phones, the server receives the neighborhood, and not the exact point, uses it to choose the offer and keeps nothing. If we want to measure, we count how many offers became bookings for each court, without names.

There are also laws for personal data, such as the LGPD in Brazil and the GDPR in Europe. They ask for a clear purpose and an end, and "it may be useful" is not a purpose. I would call the person who answers for this in the company before we write any code, because I am not a lawyer.

If the company still decides to keep the location, I want it in writing: for what, who reads it, for how many days, the job that deletes it with a test, and how a person turns it off. And I would add this new store to our threat model.

**Rubric**

- Finds the need behind the request, and does not only say no
- Explains the damage with a concrete example of a person
- Proposes a way that collects less, or that keeps nothing
- Asks for a purpose, for who reads it and for an end that some code applies
- Knows that laws exist, and calls the right person without playing the lawyer

**Lessons:** [Finding Threats with STRIDE](../../../../modules/m01/finding-threats-with-stride/README.md), [Security Requirements](../../../../modules/m01/security-requirements/README.md), [Reviewing Access Control](../../../../modules/m04/reviewing-access-control/README.md), [Abusing a Business Rule](../../../../modules/m04/abusing-a-business-rule/README.md), [Checking the Other Side](../../../../modules/m06/checking-the-other-side/README.md), [Keeping Less Personal Data](../../../../modules/m06/keeping-less-personal-data/README.md), [Limits on Expensive Work](../../../../modules/m07/limits-on-expensive-work/README.md), [Failing Safely](../../../../modules/m07/failing-safely/README.md)

---

[Guide](../../../../README.md) · [Back to the statements](../../../../interviews/mocks/mid/README.md)

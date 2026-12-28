# Senior Mock Interview

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

**Difficulty:** advanced · 60 minutes

Use a clock and answer aloud. Do not open the answers before the end. Give one point for each line of the rubric that you covered.

## Context

You are a candidate for a senior backend position in a company with a system for medical laboratories. Forty developers in six teams use the same platform, and hospitals read the results of exams through it. You would be the person that the teams call when a decision has risk. The interviewers want to hear trade-offs, the order of your actions and how you bring people along, and not only the right technique.

## Stage 1: Delivering with a known flaw

**12 minutes**

A team delivers tomorrow a new page for hospitals, and the contract has a fine for each day of delay. Today they found that the link to download a result works for anyone who has it, without a login, and never expires. They want to deliver and repair it "in the next sprint". They ask you to approve. What do you do?

## Stage 2: A key in a public repository

**12 minutes**

Friday, 16:40. A developer writes to you, nervous: last Tuesday they published a small tool in their own public repository, and one file had the key of our service that sends results to hospitals. They already deleted the file, and ask if it is solved. Lead this.

## Stage 3: Read this policy

**14 minutes**

One service of the platform keeps its permissions in this file. A role matches `resource:action`, and `*` means anything. An action that no line mentions follows `default`. The team wants to add the role `intern` tomorrow. Read the file, say what it really allows, and tell us what you change and in which order, without stopping the laboratories.

```yaml
default: allow
roles:
  doctor: ["results:read", "results:write"]
  reception: ["patients:read", "patients:write"]
  support: ["*:read"]
  billing: ["invoices:*", "results:read"]
services:
  nightly-report:
    key: shared
    expires: never
    allow: ["*:*"]
exceptions:
  - person: former-lab-director
    allow: ["results:write"]
    reason: "temporary, until the migration ends"
```

## Stage 4: Six teams, six ways to check

**12 minutes**

Each team wrote its own check for "this result belongs to this hospital". In the last year, three of them had the same flaw at different times. The director gives you 90 days and no new people. What is your plan, and what do you leave out?

## Stage 5: "Are we getting better?"

**10 minutes**

After six months, the director asks: "we spend time on security, and the only number that I see is 340 findings of the scanner. Are we better than before?" What do you answer, and what would you show each quarter?

---

[Guide](../../../README.md) · [Answers](../../../interviews/mocks/senior/answers/README.md)

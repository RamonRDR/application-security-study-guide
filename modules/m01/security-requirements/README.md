# Security Requirements

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Turn a threat into a requirement that a test can check

## Prerequisites

[Ordering by Risk](../ordering-by-risk/README.md) and the way of writing a test of [Your First Security Test](../../m00/your-first-security-test/README.md).

## Concepts

A threat says what someone could do. The team also needs to know when the work is finished. A requirement is the sentence that says it, and it has four parts:

1. **Who:** a supplier,
2. **Action:** who opens the order of another company,
3. **Answer:** receives 404,
4. **Effect:** and the page does not show the item or the price.

Compare with "access to orders must be secure". Two people read it and imagine two systems, and no test can say that it is false. If you cannot imagine the test, the sentence is a wish.

Say what must be true, and not how to do it. "`find_order` must compare the company" ties the team to one function. The rule about the supplier stays valid when that function no longer exists. And write the other side too: "the staff opens the order of any company". Without it, a portal that refuses everyone meets the requirement.

Some requirements do not fit a test. "The key of the feed changes when someone leaves the team" is checked by a person, with a date in a list. It is still a good requirement, because someone can say yes or no.

## Examples

This is T4 as a test, in a new file, `tests/test_requirements.py`:

```python
def test_a_supplier_does_not_open_the_order_of_a_competitor(log_in):
    answer = log_in("ana").get("/orders/3")
    assert answer.status_code == 404
    assert "Wooden pallets" not in answer.text
```

Why 404, and not 403? A 403 would tell Ana that order 3 exists. Here the answer is the same as for an order that does not exist. The team chooses, and the requirement records the choice.

Run it and see it fail. You will not fix this flaw now, because it is the subject of M04, and a test that stays red hides the next problem. So change the file and mark the test as an expected failure, with the number of the threat:

```python
import pytest


@pytest.mark.xfail(strict=True, reason="T4, waits for M04")
def test_a_supplier_does_not_open_the_order_of_a_competitor(log_in):
    answer = log_in("ana").get("/orders/3")
    assert answer.status_code == 404
    assert "Wooden pallets" not in answer.text
```

```bash
python -m pytest -q -rx tests/test_requirements.py
```

## Expected results

Without the mark, the test proves the threat (the output is shortened):

```text
>       assert answer.status_code == 404
E       assert 200 == 404
E        +  where 200 = <Response [200 OK]>.status_code
1 failed in 0.08s
```

With the mark, the requirement is on a list of open work, and the suite stays green (also shortened):

```text
XFAIL tests/test_requirements.py::test_a_supplier_does_not_open_the_order_of_a_competitor - T4, waits for M04
1 xfailed in 0.09s
```

The word `strict` matters. When someone fixes the portal, the test passes, and [pytest reports that as a failure](https://docs.pytest.org/en/stable/how-to/skipping.html), because the mark became false:

```text
[XPASS(strict)] T4, waits for M04
```

Then you delete the mark, and the test becomes a common one that protects the fix.

## Common errors

Marking a test before seeing it fail: `xfail` also hides a wrong address or a typing mistake in the test. "Must follow the best practices": which ones, and who checks? Putting three rules in one sentence: when the test fails, nobody knows which. Inventing a limit, such as 5 MB, and presenting it as a law: write that the team chose it, and why.

## Safety

A list of requirements that wait is a list of open doors. In a real project, keep it in a private place, with a date for each line. In a public repository, a test with the reason "anyone can become staff" tells everyone before you fix it.

## Guided activity

1. Add the section `## Requirements`. Write one for each of T1, T5, T7 and T9, with the four parts and the number of the threat.
2. Turn T5 into a test in `tests/test_requirements.py`. See it fail, read the reason, and then mark it. The page "Profile" shows the name, the company and the role.
3. For the other three, write only the name of the test, as a full sentence.
4. Repair this requirement: "The system must protect passwords against hackers with strong security".

Compare with the [answer](../answers/README.md#security-requirements).

## Summary

A requirement says who, does what, receives which answer and with which effect, and does not say how to build it. If no one can say "this is false", rewrite it. A strict expected failure keeps the open ones visible and tells you when one is met.

## Navigation

[Guide](../../../README.md) · [Previous: Ordering by Risk](../ordering-by-risk/README.md) · [Next: Keeping the Model Alive](../keeping-the-model-alive/README.md)

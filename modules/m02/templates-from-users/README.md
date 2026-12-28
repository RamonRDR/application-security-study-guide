# Templates from Users

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Let a person customize a text without letting the text run

## Prerequisites

[Running System Commands](../running-system-commands/README.md). Go back to the folder `my-stockgate`.

## Concepts

A person can write a greeting in the profile, and `{{ company }}` in it becomes the name of the company. The portal does this by giving the text to Jinja2, the same engine that builds the pages.

A template language is a small programming language. It calculates, repeats and reads attributes of objects. A person who writes a template writes a program that runs on your server. The feature needed one name, and the portal gave a whole language.

Keep two things apart:

- **A value inside your template** is normal and safe: you wrote the template, and the person fills a space.
- **The text of a person as the template**, in `from_string(text)`, is an injection.

The portal uses the sandbox of Jinja2, which blocks the most dangerous attributes. In this guide it only protects your machine during the practice. The template still runs, can still use a lot of memory, and [the documentation of Jinja2](https://jinja.palletsprojects.com/en/stable/sandbox/) says that the sandbox alone is not perfect security.

## Examples

With the portal running, save the greeting `{{ 111 * 111 }}` in the profile of Ana. Then write the rule as a test:

```python
def test_the_greeting_does_not_run(log_in):
    page = log_in("ana").post("/profile", data={"greeting": "{{ 111 * 111 }} for {{ company }}"}).text
    assert "{{ 111 * 111 }} for Serra Azul" in page
    assert "12321" not in page
```

The fix does only what the feature promised. In `app/people.py`, delete the import of `SandboxedEnvironment` and add, above `profile`:

```python
def read_greeting(text: str, company: str) -> str:
    """The only thing that a greeting can do is to show the company."""
    return text.replace("{{ company }}", company)
```

In `profile`, this line takes the place of the comments and of the sandbox:

```python
    greeting = read_greeting(person["greeting"], person["company"])
```

## Expected results

Before the fix, the profile shows `12321`: the server did the calculation. After it, the page shows the text `{{ 111 * 111 }}`, and `Hello, Serra Azul!` still works:

```bash
python ../application-security-study-guide/practice/check.py greeting-runs-as-a-template
```

```text
1 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

The fix also closed a bug: a greeting with a mistake, such as `{{ 1`, made the profile answer 500 every time. The cost is a stricter form. `{{company}}`, without spaces, worked before and now stays as text. In a real system, look at the saved greetings before you change this.

## Common errors

Refusing `{{`: Jinja2 also has `{% %}`, and the checker uses it. Using `text.format(person=person)`: the format of Python reads attributes too, so `{person.__class__}` leaves the list of names. Joining the text of a person to your template with an f-string before rendering: it is the same injection, one line earlier.

## Safety

The multiplication proves that the text runs. Stop there. Looking for a way out of the sandbox teaches nothing about the fix, which is to not run the text.

## Guided activity

The suppliers ask for a second name, `{{ phone }}`. The script `practice/m02/templates-from-users/greeting.py` has two ways of filling a list of names:

```python
def fill_in_turns(text, values):
    for name, value in values.items():
        text = text.replace("{{ " + name + " }}", value)
    return text


def fill_once(text, values):
    return NAME.sub(lambda found: values.get(found[1], found[0]), text)
```

1. A company registered itself with the name `{{ phone }} Ltd`. Predict what `Hello, {{ company }}!` shows in each version. Run the script and compare.
2. Which rule of this module does the first version break?
3. A colleague prefers `string.Template` of Python, with `$company`. Name one advantage and one limit. Try it with the text `Hello, $company! It costs $5`.

Compare with the [answer](../answers/README.md#templates-from-users). The portal needs only the company, so do not change it.

## Summary

The text of a person is never the template. Give the smallest feature that solves the need: one name to replace, or a small list of names filled in one reading. A sandbox limits damage and does not remove the cause.

## Navigation

[Guide](../../../README.md) · [Previous: Running System Commands](../running-system-commands/README.md) · [Next: Unsafe Deserialization](../unsafe-deserialization/README.md)

"""A text with a small list of names that a person may use."""
import re

NAME = re.compile(r"\{\{ ([a-z]+) \}\}")


def fill_in_turns(text, values):
    """Wrong with two names or more: a value is read again and may be changed by the next turn."""
    for name, value in values.items():
        text = text.replace("{{ " + name + " }}", value)
    return text


def fill_once(text, values):
    """Read the text one time. A name outside the list stays as it was written."""
    return NAME.sub(lambda found: values.get(found[1], found[0]), text)


if __name__ == "__main__":
    values = {"company": "{{ phone }} Ltd", "phone": "555-0101"}
    for greeting in ("Hello, {{ company }}!", "{{ 111 * 111 }} and {{ role }}"):
        print("greeting:", greeting)
        print("  in turns:", fill_in_turns(greeting, values))
        print("  once:    ", fill_once(greeting, values))

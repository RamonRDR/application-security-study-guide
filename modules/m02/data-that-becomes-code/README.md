# Data That Becomes Code

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Recognize the shape that every injection shares

## Prerequisites

[Keeping the Model Alive](../../m01/keeping-the-model-alive/README.md) and your folder `my-stockgate`, with the environment active.

## Concepts

A program often writes a text for another program to read: a query for SQLite, a page for the browser, a line for the shell. The reader is an **interpreter**: it looks for commands inside the text and obeys them. An **injection** happens when a part that should be only data is obeyed as a command.

Every injection has the same shape:

1. One text is built from two sources: your code and someone else.
2. The text goes to an interpreter.
3. Nothing in the text says where the part of the other person begins and ends.

The third point is the cause. The interpreter does not know who wrote each letter. The fix is also always the same idea: send the data apart from the command, or in a format that marks its limits. Sometimes it is simpler to not use an interpreter at all.

## Examples

The script `practice/m02/data-that-becomes-code/three_texts.py` does the same mistake with three interpreters. Each function `joined` builds one text:

```python
eval(f"{weight} * 5")
db.execute(f"SELECT item FROM orders WHERE company = '{company}'")
f"status=open\nnote={note}\n"
```

And each function `apart` keeps the data separate:

```python
int(weight) * 5
db.execute("SELECT item FROM orders WHERE company = ?", (company,))
json.dumps({"status": "open", "note": note})
```

Predict what each one does with the weight `1 + 1`, with the company `O'Brien Papers` and with a note that has a line break followed by `status=approved`. Then run it in the folder `my-stockgate`:

```bash
python ../application-security-study-guide/practice/m02/data-that-becomes-code/three_texts.py
```

## Expected results

```text
1. Python: weight 1 + 1
   joined: 6
   apart:  ValueError: invalid literal for int() with base 10: '1 + 1'
2. SQL: company O'Brien Papers
   joined: OperationalError: near "Brien": syntax error
   apart:  [('Envelopes',)]
3. Lines: a note with a line break
   joined: {'status': 'approved', 'note': 'Ready'}
   apart:  {'status': 'open', 'note': 'Ready\nstatus=approved'}
```

- **Python:** `eval` did a calculation that the visitor wrote. The result, 6, proves that the text ran, and `eval` would run any other expression too.
- **SQL:** nobody attacked. A real name has an apostrophe, and the apostrophe ended the value early. An injection is often found first as a strange bug.
- **Lines:** the reader is only a loop that splits lines, and it is an interpreter too. A line break was enough to change the status.

## Common errors

Looking for dangerous characters: the apostrophe is danger in SQL, nothing in a page, and part of a name in life. Thinking that only SQL has injections: any format with rules can have one. Seeing an f-string and calling it an injection: ask first who wrote each part.

## Safety

Arithmetic and an apostrophe are enough to prove an injection. If `1 + 1` runs, you do not need to delete a file to know what else would run.

## Guided activity

1. For each line of `my-stockgate`, say who wrote each part of the text, which interpreter reads it and if there is an injection: the query in `orders` and the greeting in `profile` (`app/orders.py` and `app/people.py`), and `{{ comment.text|safe }}` in `app/templates/order.html`.
2. The same query has `{rule}`. Is that an injection?
3. A program writes `ana;Paper boxes;12000` in a CSV file with `";".join(...)`. Which item name breaks it, and what would you use?

Compare with the [answer](../answers/README.md#data-that-becomes-code).

## Summary

Two sources, one text, one interpreter: that is the shape of every injection. Ask who wrote each part and who reads the whole. Then send the data apart, or do not use an interpreter.

## Navigation

[Guide](../../../README.md) · [Next: Validating at the Border](../validating-at-the-border/README.md)

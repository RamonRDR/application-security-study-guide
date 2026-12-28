# Unsafe Deserialization

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Replace a format that can run code with one that carries only data

## Prerequisites

[Templates from Users](../templates-from-users/README.md). This lesson uses a small script and does not change the portal.

## Concepts

To save an object in a file, a cookie or a queue, a program turns it into bytes. That is **serialization**. Reading the bytes and building the object again is **deserialization**, and here is the question: what may the bytes ask for?

- **JSON** can describe texts, numbers, booleans, `null`, lists and objects. There is no way to write "call this function" in it.
- **pickle**, of Python, can save almost any object. To do that, its bytes are instructions, and one of them calls a function. [Its documentation](https://docs.python.org/3/library/pickle.html) warns that data made on purpose runs code while it is being read.

So `pickle.loads` is an interpreter, and the shape is the one that you know. Other formats have the same problem with other names. In YAML, the package PyYAML has `yaml.load`, whose danger depends on the loader that you choose, and [`yaml.safe_load`](https://pyyaml.org/wiki/PyYAMLDocumentation), which accepts only plain data.

## Examples

Imagine that the portal lets people export a search to a file and import it later. The script `practice/m02/unsafe-deserialization/saved_search.py` reads it in two ways. The first checks the type after reading:

```python
def read_with_pickle(content):
    saved = pickle.loads(content)
    if not isinstance(saved, dict):
        raise ValueError("not a search")
    return saved
```

This class builds a file that asks for a call to `print`:

```python
class Surprise:
    def __reduce__(self):
        return print, ("this ran while the file was being read",)
```

The second way uses JSON and then checks the length, the fields and each value:

```python
def read_with_json(content):
    if len(content) > 1000:
        raise ValueError("too long")
    saved = json.loads(content)
    if not isinstance(saved, dict) or set(saved) != {"search", "sort"}:
        raise ValueError("wrong fields")
    if not isinstance(saved["search"], str) or len(saved["search"]) > 100:
        raise ValueError("wrong search")
    if saved["sort"] not in SORTS:
        raise ValueError("wrong sort")
    return saved
```

```bash
python ../application-security-study-guide/practice/m02/unsafe-deserialization/saved_search.py
```

## Expected results

```text
a good pickle:
  accepted: {'search': 'tape', 'sort': 'price'}
another pickle:
this ran while the file was being read
  refused: ValueError
a good JSON:
  accepted: {'search': 'tape', 'sort': 'price'}
another JSON:
  refused: ValueError
the pickle as JSON:
  refused: UnicodeDecodeError
```

Look at the order in the second case. The sentence appears, and only then the check refuses. The file was refused and its code had already run. `print` could be any other function, with the permissions of the portal.

The fourth case shows why JSON alone is not enough. `price DESC` is perfect JSON and a wrong choice. The format removes the code, and the validation checks the content.

## Common errors

Checking after `pickle.loads`: too late, as you saw. "The file comes from our own cache": then the question is who can write in the cache. Signing the pickle and accepting it from others: a signature proves who made the file, and not that it is harmless. Whoever has the key, or steals it, runs code on your server. Signing makes sense only when your system is the one that writes and reads, and even there JSON is a smaller risk.

## Safety

The proof prints a sentence and stops there. Never open a pickle that you received or downloaded, not even "to see what is inside": opening is running. Models of machine learning are sometimes shared in this format too.

## Guided activity

1. Say if `read_with_json` accepts each content, and which line decides: `{"search": "tape", "sort": "price", "role": "staff"}`, `{"search": 7, "sort": "price"}`, `{"search": "' OR 1 = 1 --", "sort": "item"}` and `["tape", "price"]`.
2. The team wants to save the date of the search too. JSON has no date. Decide how to write it and how to check it when reading.
3. An old service saved 5000 searches with pickle in its own disk, and nobody else writes there. Plan the change to JSON in three steps.

Compare with the [answer](../answers/README.md#unsafe-deserialization).

## Summary

Ask what the bytes may ask for. pickle can call functions while it is read, so no later check helps. Use a format that carries only data, and then validate the content like any other input.

## Navigation

[Guide](../../../README.md) · [Previous: Templates from Users](../templates-from-users/README.md) · [Next: Slow Regular Expressions](../slow-regular-expressions/README.md)

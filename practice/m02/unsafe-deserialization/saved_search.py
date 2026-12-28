"""A saved search in two formats: one can run code while it is read, the other has only data."""
import json
import pickle

SORTS = ("number", "item", "price")


class Surprise:
    """What someone else can put in the file. The effect is only a sentence on the screen."""

    def __reduce__(self):
        return print, ("this ran while the file was being read",)


def read_with_pickle(content):
    """Wrong on purpose. The check arrives after the code of the file already ran."""
    saved = pickle.loads(content)
    if not isinstance(saved, dict):
        raise ValueError("not a search")
    return saved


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


def main():
    search = {"search": "tape", "sort": "price"}
    files = [("a good pickle", read_with_pickle, pickle.dumps(search)),
             ("another pickle", read_with_pickle, pickle.dumps(Surprise())),
             ("a good JSON", read_with_json, json.dumps(search).encode()),
             ("another JSON", read_with_json, b'{"search": "tape", "sort": "price DESC"}'),
             ("the pickle as JSON", read_with_json, pickle.dumps(Surprise()))]
    for name, read, content in files:
        print(name + ":")
        try:
            print("  accepted:", read(content))
        except ValueError as error:
            print("  refused:", type(error).__name__)


if __name__ == "__main__":
    main()

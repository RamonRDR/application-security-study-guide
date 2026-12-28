# Search without Injection

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Prove and close the SQL injection in the search of a small catalog.

**Level:** Junior · **Time:** 3-4 hours · **Before:** [SQL Injection in the Portal](../../modules/m02/sql-injection-in-the-portal/README.md)

## Context

A plant nursery has a public catalog. A visitor searches by a part of the name, chooses a category, and sorts the list. The service also counts the results for the button of the page. Two people wrote it, at different moments, and each one built the SQL in a different way.

Yesterday a customer searched for `lion's` and saw an error. The owner asks you to correct "the problem of the apostrophe". You suspect that it is larger than that: the same database has plants that nobody announced yet, and the phones of the growers.

First prove the flaw with tests of your own. Then correct it, in every place that receives a text of the visitor.

## Requirements

1. `GET /plants` receives `term`, `category`, `sort` and `direction`, all optional. `GET /plants/count` receives `term` and `category`. The names and the format of the answers do not change.
2. No text of the visitor changes the query. A text that is in no name, whatever it has, finds nothing and receives 200.
3. `%`, `_` and `\` in the term are common characters: `100%` finds only a name with `100%`.
4. `sort` is `name`, `price` or `newest`, and `direction` is `asc` or `desc`. Without them, the list is by `name` and `asc`. Any other value, also an empty one, receives 422.
5. An honest search goes on working: capital letters make no difference, apostrophes and words such as `select` are found, an empty category means all of them, and an unknown one gives an empty list. Both routes agree on the number.
6. Your tests, in the folder `tests`, pass with your correction and fail with the original `app/plants.py` or the original `app/count.py`. Keep a `router` in these two files, so that the checker can put the old ones back.

## Start

Run both commands in the folder of the guide, with the environment of your Stockgate active. The first one creates the project beside the guide. The second one checks it as many times as you want, and never changes it:

```bash
python practice/exercise.py start m09/search-without-injection ../search-without-injection
python practice/exercise.py check m09/search-without-injection ../search-without-injection
```

In the new folder, `python -m app` starts the service at `http://127.0.0.1:8010`, and Ctrl+C stops it. What it saves stays in the folder `data`. Stop the service and delete this folder to begin again.

Your tests run with `python -m pytest -q`. The file `tests/conftest.py` already has a `client`. For a first look, open this address in the browser and then replace `rose` with a text of your own:

```text
http://127.0.0.1:8010/plants?term=rose
```

Make a list of the texts of the visitor that reach the SQL, in the two files, before you write the first test. There are six.

## What the checker sees

The checker sends quotes, comments, wildcards and choices that do not exist to both routes, and then searches as an honest visitor does. When everything passes, it runs your tests, and runs them again with each original file in its place.

It cannot see if the query is easy to read, if the next route will be right too, or if a test of yours fails for the reason that its name says. Use the rubric for this, and only then open the [solution](solution/README.md).

## Rubric

| Criterion | Needs work | Good | Very good |
|---|---|---|---|
| Proof | One test with an apostrophe | Each place of both routes has a test that failed before | The names of the tests say what a visitor could reach |
| Cause | Cleans or doubles characters | Values go as parameters, and columns come from the code | No text of a visitor can reach the text of the SQL, and this is visible at a glance |
| One rule | Each route has its own conditions | The two routes share the conditions | A third route would receive them without copying |
| Honest use | Some honest text stopped working | Apostrophes, `%` and common words work | The tests also protect the honest use |

## Extensions

1. The owner wants to search in the name and in the category with the same field. What changes, and what stays?
2. Even with a perfect query, this service can read the phones of the growers. How would you limit what the next mistake can reach?

---

[Guide](../../README.md) · [Solution](solution/README.md) · [Next: Orders Only for Their Owner](../orders-only-for-their-owner/README.md)

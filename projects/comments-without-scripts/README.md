# Comments without Scripts

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Show comments as text in every place of a page and add a policy as a second defense.

**Level:** Junior · **Time:** 4-6 hours · **Before:** [Content Security Policy](../../modules/m05/content-security-policy/README.md)

## Context

A hiking group has a page for each trail, and the visitors leave comments: the bridge is closed, bring water, here are my photos. Anyone writes, without a login. The page also has a small script that shows only the comments with a word.

The same comment appears in four places of the page: as text, inside an attribute, as data for the script and as a link. Each place has its own rules, and the page breaks them in four different ways. One strange comment is already in the database.

Repair the four, and then add a policy that protects the page on the day when somebody makes a mistake again. The group likes its `<3` and its accents, and does not accept losing them.

## Requirements

1. Each comment is an `article` with the class `comment` and the attribute `data-author`, which has the complete name. The text is in a `p` with the class `text`. Both appear as they were typed.
2. A comment never adds an element or an attribute to the page. Every comment adds the same ones.
3. The data for the script are in a `script` with the type `application/json` and the id `comments-data`: a list, in the order of the page, of objects with `author`, `text` and `link`.
4. A link is a complete address, `http://` or `https://` with a host. In `POST /comments`, any other receives 422, and an empty one means no link. The page shows it in an `a` with the class `link`.
5. The comments that are already in the database go on appearing. A bad link among them does not become an `a`.
6. Every answer, also a refusal, has a `Content-Security-Policy` with exactly `default-src 'none'`, `script-src 'self'`, `form-action 'self'` and `base-uri 'none'`. You may add others.
7. The scripts of the page are files of `/static/`, and no element has an attribute such as `onclick`. The filter still works.

## Start

Run both commands in the folder of the guide, with the environment of your Stockgate active. The first one creates the project beside the guide. The second one checks it as many times as you want, and never changes it:

```bash
python practice/exercise.py start m09/comments-without-scripts ../comments-without-scripts
python practice/exercise.py check m09/comments-without-scripts ../comments-without-scripts
```

In the new folder, `python -m app` starts the service at `http://127.0.0.1:8010`, and Ctrl+C stops it. What it saves stays in the folder `data`. Stop the service and delete this folder to begin again.

Open the page and press F12, to see the console and the elements. Prove each flaw with harmless text: `document.title='practice'` changes the name of the tab, and this is enough. Try one comment for each of the four places and write down which one worked and why.

## What the checker sees

The checker sends comments and reads the page as a browser does: elements, attributes and texts. It compares what a strange comment adds with what a plain one adds. It also reads the policy in three addresses.

It does not run JavaScript. So it cannot see if your filter works, or if your script writes the word of the visitor as HTML. Open the page, use the filter with `<b>`, look for red lines in the console, and compare with the [solution](solution/README.md).

## Rubric

| Criterion | Needs work | Good | Very good |
|---|---|---|---|
| Each place | One escape for everything | Text, attribute, data and link have the defense of the place | You can say what would happen with the defense of another place |
| Moment | Changes the comment when it is saved | Keeps what was typed, and escapes when it shows | Also thinks about what was saved before the rule |
| Links | A list of bad beginnings | A short list of what is accepted | The same function decides when it arrives and when it is shown |
| Policy | It has `'unsafe-inline'`, or the page stopped working | Strict, and the filter works | You tested it alone, with one of the other defenses switched off |

## Extensions

1. The group wants the photos of the visitors to appear in the page, from any site. What do you answer?
2. With the policy in place, put `safe` back in the text of the comment for a moment. Which attacks still do something?
3. An accepted link can still go to a false page. What can the service do about it?

---

[Guide](../../README.md) · [Solution](solution/README.md) · [Previous: Orders Only for Their Owner](../orders-only-for-their-owner/README.md) · [Next: Password Reset Service](../password-reset-service/README.md)

# Document Upload

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Receive, keep and deliver documents without trusting their name, type or size.

**Level:** Mid-level · **Time:** 6-8 hours · **Before:** [Receiving Files](../../modules/m07/receiving-files/README.md), [Paths That Escape](../../modules/m07/paths-that-escape/README.md)

## Context

An accountant asks the customers for invoices and photos of receipts. A prototype receives them, and it was meant to live for one week. It keeps each file with the name that the customer gave, believes the end of this name, and shows the file in the browser.

The body of the request is the file itself, without a form. This is a common way for an application to send a document, and it has an advantage here: your code sees each piece as it arrives, before anybody saved it.

The owner wants to open it to 400 customers on Monday. The login and the lists by person are already right. The rest is your work, mostly in `app/documents.py`.

## Requirements

1. `POST /documents?name=` receives the document in the body and answers 201 with `{"id"}`. `GET /documents` lists `id`, `name`, `type` and `size` of the documents of the person, `GET /documents/{id}` delivers one, and `DELETE /documents/{id}` answers 204. A document of someone else is 404.
2. Three kinds enter: PDF, PNG and JPEG. The first bytes decide the type, which is `application/pdf`, `image/png` or `image/jpeg`, and the end of the name has to agree: `.pdf`, `.png`, `.jpg` or `.jpeg`, in capital letters too. Everything else receives 415.
3. A document has at most `largest` bytes. The service counts them while they arrive, whatever the headers say, stops at the first piece that is too much, and answers 413.
4. Each person has at most `most` documents and `space` bytes in total. Above this, 409, also when two documents of one person arrive at the same time. A slow document does not stop the others. Deleting gives the space back.
5. The name is only shown. It has 1 to 100 characters, all printable, or receives 422. It returns as it was typed, with accents, quotes and also `../`. Two documents may have the same name.
6. The files stay in the folder `files` of the data. Their names on disk are random, with 16 characters or more, and say nothing about the person or the document.
7. After any refusal, a visitor who goes away in the middle, or a deletion, no file is left on the disk.
8. A delivered document has its type, `Content-Disposition: attachment` with the name, and `X-Content-Type-Options: nosniff`.

## Start

Run both commands in the folder of the guide, with the environment of your Stockgate active. The first one creates the project beside the guide. The second one checks it as many times as you want, and never changes it:

```bash
python practice/exercise.py start m09/document-upload ../document-upload
python practice/exercise.py check m09/document-upload ../document-upload
```

In the new folder, `python -m app` starts the service at `http://127.0.0.1:8010`, and Ctrl+C stops it. What it saves stays in the folder `data`. Stop the service and delete this folder to begin again.

The tokens are `practice-ines` and `practice-tomas`. With the service running, open Python in another terminal, with the same environment, and send a page that says it is a document:

```python
import httpx2
ines = httpx2.Client(base_url="http://127.0.0.1:8010", headers={"Authorization": "Bearer practice-ines"})
print(ines.post("/documents", params={"name": "../moved.pdf"}, content=b"<h1>practice</h1>").text)
```

Then look at the folder `data`. The prototype has a limit of the exercise that refuses a path outside this folder, so that a try never touches your files. It is not the fix, and it leaves with your correction.

## What the checker sees

The checker uses small limits. It sends some documents piece by piece, to know how many pieces you took, to go away in the middle, and to let a second document end while the first one arrives. After each refusal it looks at the disk.

It does not see what happens if the machine stops between the file and the table, and it does not open a PDF. Think about both before you read the [solution](solution/README.md).

## Rubric

| Criterion | Needs work | Good | Very good |
|---|---|---|---|
| Name | It is cleaned and used on the disk | It is only a text of the table | No function that touches the disk receives it |
| Resources | Measures at the end | Counts while it arrives | Refuses early who is already full, and decides again at the end |
| Cleaning | Some refusal leaves a file | One place cleans after every exit | You know which failure still leaves a file, and how to find it |
| Reader | The browser may show the document | Attachment, right type and `nosniff` | You can say what a document may still do to who opens it |

## Extensions

1. The machine stops just after the file was written and before the line was saved. What is left, and how do you find it?
2. A visitor sends one byte per minute. Which of your limits stops this visitor?
3. The accountant wants to see the photos inside the page, without saving them. What do you change?

---

[Guide](../../README.md) · [Solution](solution/README.md) · [Previous: Password Reset Service](../password-reset-service/README.md) · [Next: Signed Webhook Receiver](../signed-webhook-receiver/README.md)

# Archives and Their Contents

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Limit the size, the number and the paths of the files inside an archive

## Prerequisites

[Paths That Escape](../paths-that-escape/README.md).

## Concepts

Bruno wants to send twenty documents in one ZIP. The portal refuses it, because a ZIP is not in the list of kinds. That is a decision, and it is a good one while nobody needs more. This lesson shows what the decision avoids, and what to write on the day when the answer is yes.

An archive is a list of names, sizes and contents, and the visitor wrote all of it. The checks of the last two lessons look at the outside of one file. Inside, everything starts again:

- **Size.** Zeros compress about a thousand times. A limit on what arrives says nothing about what comes out.
- **Number.** Many tiny files also use the disk and the time.
- **Paths.** An entry may be called `../../outside.txt`.
- **Links.** An entry may be a link to a file that is not in the archive.

The list also has the size of each file. Refuse by it first, because it costs almost nothing. But the sender wrote that number, so count again the bytes that really come out, and stop in the middle when they pass the limit.

## Examples

Copy the folder of the lesson, from the folder that contains `application-security-study-guide`:

```bash
cp -r application-security-study-guide/practice/m07/archives-and-their-contents my-archives
cd my-archives
python make_archives.py
```

It creates eight small archives. Before you open them with a program, read `open_archives.py`. `check_list` looks at what each archive says about itself, and `read_all` counts what really arrives:

```python
def read_all(archive):
    """Read in small pieces and count the bytes that really arrive."""
    entries = [entry for entry in archive.infolist() if not entry.is_dir()]
    check_list(entries)
    found, total = {}, 0
    for entry in entries:
        content = b""
        with archive.open(entry) as file:
            while piece := file.read(65536):
                total += len(piece)
                content += piece
                if len(content) > LARGEST_FILE or total > LARGEST_TOTAL:
                    raise Refused("more bytes than it said")
        found[entry.filename] = content
    return found
```

From the names of the archives, write down which ones you expect it to refuse, and run it:

```bash
python open_archives.py
```

## Expected results

The first program prints the sizes. The largest content, 5 MB of zeros, travels in 5 KB:

```text
good.zip        262 bytes
many.zip       2929 bytes
large.zip      4988 bytes
total.zip      3962 bytes
outside.zip     259 bytes
link.zip        140 bytes
false.zip      2068 bytes
twice.zip       261 bytes
```

And the second one:

```text
false.zip    refused: Bad CRC-32 for file 'scan.pdf'
good.zip     2 file(s) read
large.zip    refused: a file that is too large
link.zip     refused: a link
many.zip     refused: too many files
outside.zip  refused: a path that leaves the folder
total.zip    refused: too large in total
twice.zip    2 file(s) read
```

Look at `false.zip`. Its list says 100 bytes, and there are 2,000,000. In our run, Python 3.12 stopped at byte 100 and noticed that the sum of control was wrong, so our count did not have to act. The program `unzip` of the same machine believed the content and wrote the 2,000,000 bytes. Keep the count: it does not depend on how a library behaves.

## Common errors

Calling `extractall` first and checking the folder later: the disk is already full. Limiting only each file: `total.zip` passes with four files that are small enough. Trusting that the library cleans the paths: the [documentation of Python](https://docs.python.org/3/library/zipfile.html#zipfile.ZipFile.extractall) says that it tries, and still asks you to inspect the archive first. Opening the archives that are inside the archive: the limits start again at each level.

## Safety

The archives of the practice are small on purpose: a few megabytes prove the idea. Do not create or download a huge one "to see", because it can stop your computer, and never send one to a service. Sending it is an attack, even as a test.

## Guided activity

1. `twice.zip` was accepted. List its names with `python -m zipfile -l archives/twice.zip`. What happens to someone who extracts it on Windows? Write a rule in `check_list` that refuses it, and check that `good.zip` still passes.
2. The files of `large.zip` are only zeros, not a PDF. Say which functions of `app/documents.py` each content should pass through before the portal keeps it, and which limit of the order counts here too.
3. Bruno insists on the ZIP. Give Nortefrio two options, with the cost of each one, and recommend one.

Compare with the [answer](../answers/README.md#archives-and-their-contents).

## Summary

An archive is many files from outside. Limit the number, each size, the total and the paths, and refuse links, before writing anything. Read the list first, and then count the real bytes. And ask if you need archives at all.

## Navigation

[Guide](../../../README.md) · [Previous: Paths That Escape](../paths-that-escape/README.md) · [Next: Addresses from Visitors](../addresses-from-visitors/README.md)

"""Look inside each archive before using it. Nothing is written to the disk."""
import stat
import sys
import zipfile
from pathlib import Path, PurePosixPath

MOST_FILES = 20
LARGEST_FILE = 1_000_000
LARGEST_TOTAL = 3_000_000


class Refused(Exception):
    """The text says why."""


def check_list(entries):
    """What the archive says about itself. It costs almost nothing, and it may be false."""
    if len(entries) > MOST_FILES:
        raise Refused("too many files")
    for entry in entries:
        path = PurePosixPath(entry.filename.replace("\\", "/"))
        if path.is_absolute() or ".." in path.parts or ":" in entry.filename:
            raise Refused("a path that leaves the folder")
        if stat.S_ISLNK(entry.external_attr >> 16):
            raise Refused("a link")
        if entry.file_size > LARGEST_FILE:
            raise Refused("a file that is too large")
    if sum(entry.file_size for entry in entries) > LARGEST_TOTAL:
        raise Refused("too large in total")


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


def result(path):
    try:
        with zipfile.ZipFile(path) as archive:
            return "%d file(s) read" % len(read_all(archive))
    except Refused as refusal:
        return "refused: %s" % refusal
    except (zipfile.BadZipFile, NotImplementedError, RuntimeError, EOFError) as error:
        # Damaged, encrypted, or in a format that Python does not open.
        return "refused: %s" % error


def main(paths):
    for path in paths or sorted(Path("archives").glob("*.zip")):
        print("%-12s %s" % (Path(path).name, result(path)))


if __name__ == "__main__":
    main(sys.argv[1:])

"""Create eight small and harmless archives in the folder `archives`. The largest one opens into 5 MB of zeros."""
import io
import stat
import struct
import zipfile
from pathlib import Path

PDF = b"%PDF-1.7 practice"


def archive(files):
    """Each file is a name, or a ZipInfo, and its content."""
    memory = io.BytesIO()
    with zipfile.ZipFile(memory, "w", zipfile.ZIP_DEFLATED) as out:
        for name, content in files:
            out.writestr(name, content, zipfile.ZIP_DEFLATED)
    return memory.getvalue()


def link(name, target):
    """An entry that says: I am a link, and my content is the path where I lead."""
    entry = zipfile.ZipInfo(name)
    entry.create_system = 3
    entry.external_attr = (stat.S_IFLNK | 0o777) << 16
    return entry, target


def with_false_size(data, size):
    """Write another size in the two headers of an archive that has only one file."""
    data = bytearray(data)
    struct.pack_into("<I", data, 22, size)
    struct.pack_into("<I", data, data.rfind(b"PK\x01\x02") + 24, size)
    return bytes(data)


def all_archives():
    return {
        "good.zip": archive([("invoice.pdf", PDF), ("photos/box.png", b"\x89PNG\r\n\x1a\n practice")]),
        "many.zip": archive([("page-%d.pdf" % number, PDF) for number in range(1, 26)]),
        "large.zip": archive([("scan.pdf", bytes(5_000_000))]),
        "total.zip": archive([("scan-%d.pdf" % number, bytes(900_000)) for number in range(1, 5)]),
        "outside.zip": archive([("invoice.pdf", PDF), ("../../outside.txt", b"practice")]),
        "link.zip": archive([link("invoice.pdf", b"../../stockgate.db")]),
        "false.zip": with_false_size(archive([("scan.pdf", bytes(2_000_000))]), 100),
        "twice.zip": archive([("invoice.pdf", PDF), ("Invoice.pdf", b"%PDF-1.7 another price")]),
    }


def main():
    folder = Path("archives")
    folder.mkdir(exist_ok=True)
    for name, data in all_archives().items():
        (folder / name).write_bytes(data)
        print("%-12s %6d bytes" % (name, len(data)))


if __name__ == "__main__":
    main()

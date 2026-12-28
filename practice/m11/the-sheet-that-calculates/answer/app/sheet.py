"""Writes a CSV file that people open in a spreadsheet."""
import csv
import io

# A spreadsheet reads a cell that begins with one of these as a formula.
FORMULA = ("=", "+", "-", "@", "\t", "\r", "\n")


def as_text(cell: str | int) -> str | int:
    """A text never becomes a formula. A number was written by our own code, so "-2" stays a number."""
    return "'" + cell if isinstance(cell, str) and cell.startswith(FORMULA) else cell


def make_sheet(columns: list[str], rows: list[list[str | int]]) -> str:
    file = io.StringIO(newline="")
    # The module puts quotes around commas, quotes and line breaks, so a text cannot begin another cell.
    writer = csv.writer(file)
    writer.writerow(columns)
    writer.writerows([as_text(cell) for cell in row] for row in rows)
    return file.getvalue()

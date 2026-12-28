"""Writes a CSV file that people open in a spreadsheet. This file has defects on purpose."""


def make_sheet(columns: list[str], rows: list[list[str | int]]) -> str:
    lines = [",".join(columns)]
    for row in rows:
        lines.append(",".join(str(cell) for cell in row))
    return "\r\n".join(lines) + "\r\n"

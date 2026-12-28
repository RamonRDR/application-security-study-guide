"""The label of a box. Four texts of a supplier enter the page, each one in a different place."""


def label(item: str, note: str, site: str, color: str) -> str:
    return f"""<!doctype html>
<h1>{item}</h1>
<input name=note value={note}>
<a href="{site}">Site of the supplier</a>
<script>const color = "{color}";</script>
"""

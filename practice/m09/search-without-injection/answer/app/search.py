"""The conditions of a search, for every route that needs them. The visitor never writes a piece of SQL."""
import re

CONDITIONS = "published = 1 AND name LIKE :pattern ESCAPE '\\' AND (:category = '' OR category = :category)"
# The name of a column cannot be a parameter. The visitor chooses a key, and the SQL is always from here.
COLUMNS = {"name": "name", "price": "price", "newest": "id"}
DIRECTIONS = {"asc": "ASC", "desc": "DESC"}


def values(term: str, category: str) -> dict[str, str]:
    """In LIKE, % and _ are wildcards. The backslash turns them, and itself, into common characters."""
    return {"pattern": "%" + re.sub(r"([\\%_])", r"\\\1", term) + "%", "category": category}

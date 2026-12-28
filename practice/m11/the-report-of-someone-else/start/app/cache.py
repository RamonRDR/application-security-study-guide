"""Keeps answers in the memory of the service. This file belongs to an exercise that is wrong on purpose."""
from collections.abc import Hashable
from typing import Any


class Cache:
    def __init__(self) -> None:
        self.kept: dict[Hashable, Any] = {}

    def get(self, key: Hashable) -> Any:
        """What was kept with this key, or None."""
        return self.kept.get(key)

    def put(self, key: Hashable, value: Any) -> None:
        self.kept[key] = value

    def remove(self, key: Hashable) -> None:
        self.kept.pop(key, None)

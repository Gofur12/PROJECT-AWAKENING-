"""In-memory episodic store. Durable SQLite persistence is planned for F2."""
from collections import deque
from typing import Any

class EpisodicMemory:
    def __init__(self, capacity: int = 1000) -> None:
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        self._items: deque[dict[str, Any]] = deque(maxlen=capacity)

    def remember(self, episode: dict[str, Any]) -> None:
        self._items.append(dict(episode))

    def recent(self, limit: int = 10) -> list[dict[str, Any]]:
        if limit <= 0:
            return []
        return list(self._items)[-limit:]

    def __len__(self) -> int:
        return len(self._items)

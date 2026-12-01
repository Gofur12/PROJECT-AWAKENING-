"""Bounded global workspace with simple salience-based competition."""
from collections import deque
from dataclasses import dataclass, field
from typing import Any

@dataclass
class WorkspaceEvent:
    kind: str
    payload: dict[str, Any]
    salience: float = 0.5
    cycle: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.salience = max(0.0, min(1.0, float(self.salience)))

    def to_dict(self) -> dict[str, Any]:
        return {"kind": self.kind, "payload": self.payload, "salience": self.salience,
                "cycle": self.cycle, "metadata": self.metadata}

class GlobalWorkspace:
    def __init__(self, capacity: int = 16) -> None:
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        self._events: deque[WorkspaceEvent] = deque(maxlen=capacity)

    def publish(self, event: WorkspaceEvent) -> None:
        self._events.append(event)

    def attend(self, limit: int = 4) -> list[WorkspaceEvent]:
        if limit < 1:
            return []
        selected = sorted(self._events, key=lambda e: e.salience, reverse=True)[:limit]
        self._events.clear()
        return selected

    def __len__(self) -> int:
        return len(self._events)

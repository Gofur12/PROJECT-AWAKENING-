"""SQLite-backed episodic memory with a small, dependency-free API."""
from __future__ import annotations
import json, os, sqlite3, time
from pathlib import Path
from typing import Any

def default_database_path() -> Path:
    """Return the local state path; AWAKENING_HOME can override it."""
    return Path(os.environ.get("AWAKENING_HOME", ".awakening")) / "episodes.sqlite3"

class EpisodicMemory:
    """Persistent event history. Pass ":memory:" for an isolated in-memory store."""
    def __init__(self, db_path: str | Path | None = None, capacity: int = 10_000) -> None:
        if capacity < 1: raise ValueError("capacity must be at least 1")
        self.capacity = capacity
        self.db_path = str(db_path) if db_path is not None else str(default_database_path())
        if self.db_path != ":memory:": Path(self.db_path).expanduser().parent.mkdir(parents=True, exist_ok=True)
        self._connection = sqlite3.connect(self.db_path)
        self._connection.row_factory = sqlite3.Row
        self._connection.execute("""CREATE TABLE IF NOT EXISTS episodes (id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, created_at REAL NOT NULL, content_json TEXT NOT NULL)""")
        self._connection.execute("CREATE INDEX IF NOT EXISTS idx_episodes_kind_id ON episodes(kind, id)")
        self._connection.commit()

    def remember(self, episode: dict[str, Any]) -> int:
        """Persist an episode and return its database identifier."""
        if not isinstance(episode, dict): raise TypeError("episode must be a dictionary")
        kind = str(episode.get("kind", "unknown"))
        content = json.dumps(episode, ensure_ascii=False, separators=(",", ":"))
        cursor = self._connection.execute("INSERT INTO episodes(kind, created_at, content_json) VALUES (?, ?, ?)", (kind, time.time(), content))
        self._connection.execute("DELETE FROM episodes WHERE id NOT IN (SELECT id FROM episodes ORDER BY id DESC LIMIT ?)", (self.capacity,))
        self._connection.commit()
        return int(cursor.lastrowid)

    def recent(self, limit: int = 10, kind: str | None = None) -> list[dict[str, Any]]:
        """Return newest episodes first; optionally filter by event kind."""
        if limit <= 0: return []
        if kind is None:
            rows = self._connection.execute("SELECT content_json FROM episodes ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        else:
            rows = self._connection.execute("SELECT content_json FROM episodes WHERE kind = ? ORDER BY id DESC LIMIT ?", (kind, limit)).fetchall()
        return [json.loads(row["content_json"]) for row in rows]

    def count(self) -> int:
        return int(self._connection.execute("SELECT COUNT(*) FROM episodes").fetchone()[0])
    def close(self) -> None: self._connection.close()
    def __len__(self) -> int: return self.count()
    def __enter__(self) -> "EpisodicMemory": return self
    def __exit__(self, *_: object) -> None: self.close()
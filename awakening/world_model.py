"""Frequency-based next-event baseline for prediction experiments."""
from collections import Counter
class WorldModel:
    def __init__(self) -> None:
        self._counts: Counter[str] = Counter()
        self._errors: list[dict] = []

    def predict(self, kind: str) -> str | None:
        if not self._counts:
            return None
        return self._counts.most_common(1)[0][0]

    def learn(self, kind: str) -> None:
        self._counts[kind] += 1

    def errors(self) -> list[dict]:
        return list(self._errors)

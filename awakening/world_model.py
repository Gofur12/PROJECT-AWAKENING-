"""Frequency-based next-event baseline with explicit prediction-error history."""
from collections import Counter

class WorldModel:
    def __init__(self) -> None:
        self._counts: Counter[str] = Counter()
        self._errors: list[dict] = []

    def predict(self, kind: str | None = None) -> str | None:
        """Predict the most frequent previously observed event kind."""
        if not self._counts:
            return None
        return self._counts.most_common(1)[0][0]

    def record_error(self, actual: str, predicted: str | None, error: float) -> None:
        self._errors.append({
            "actual": actual,
            "predicted": predicted,
            "error": max(0.0, min(1.0, float(error))),
        })

    def learn(self, kind: str) -> None:
        self._counts[kind] += 1

    def errors(self) -> list[dict]:
        return list(self._errors)

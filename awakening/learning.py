"""Tiny online learning component using pure Python; inspectable and CPU-light."""
from __future__ import annotations
import json
from pathlib import Path

class OnlineLearner:
    def __init__(self, path: str | None = None, learning_rate: float = 0.15) -> None:
        self.path = Path(path) if path else None
        self.learning_rate = learning_rate
        self.weights: dict[str, dict[str, float]] = {}
        self.examples = 0
        if self.path and self.path.exists():
            try:
                data = json.loads(self.path.read_text(encoding="utf-8"))
                self.weights = data.get("weights", {})
                self.examples = int(data.get("examples", 0))
            except (ValueError, OSError):
                pass

    def predict(self, features: dict[str, float]) -> dict[str, float]:
        scores = {label: sum(weights.get(key, 0.0) * float(value) for key, value in features.items())
                  for label, weights in self.weights.items()}
        if not scores:
            return {}
        maximum = max(scores.values())
        exps = {label: __import__("math").exp(max(-30, score - maximum)) for label, score in scores.items()}
        total = sum(exps.values()) or 1.0
        return {label: score / total for label, score in exps.items()}

    def learn(self, features: dict[str, float], label: str) -> None:
        probabilities = self.predict(features)
        if label not in self.weights:
            self.weights[label] = {}
        labels = set(self.weights) | {label}
        for current in labels:
            target = 1.0 if current == label else 0.0
            weights = self.weights.setdefault(current, {})
            probability = probabilities.get(current, 0.0)
            for key, value in features.items():
                weights[key] = weights.get(key, 0.0) + self.learning_rate * (target - probability) * float(value)
        self.examples += 1
        self.save()

    def save(self) -> None:
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps({"weights": self.weights, "examples": self.examples}, indent=2), encoding="utf-8")

    def snapshot(self) -> dict:
        return {"examples": self.examples, "labels": list(self.weights), "algorithm": "online softmax classifier"}

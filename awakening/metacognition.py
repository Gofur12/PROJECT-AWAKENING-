"""Simple uncertainty/error monitor; not a consciousness detector."""
class Metacognition:
    def __init__(self) -> None:
        self._errors: list[float] = []

    def record(self, prediction_error: float) -> None:
        self._errors.append(max(0.0, min(1.0, float(prediction_error))))

    def snapshot(self) -> dict:
        n = len(self._errors)
        return {"observations": n, "mean_prediction_error":
                (sum(self._errors) / n if n else None),
                "uncertainty_note": "Prototype metric; not evidence of subjective experience."}

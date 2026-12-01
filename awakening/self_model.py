"""Inspectable model of the software agent's own operational state."""
class SelfModel:
    def __init__(self) -> None:
        self._state = {"cycle": 0, "attended_count": 0, "status": "initialized",
                       "capabilities": ["receive_events", "select_salient_events", "store_episodes"],
                       "known_limits": ["no subjective-experience measurement", "no autonomous external actions"]}

    def update(self, cycle: int, attended_count: int) -> None:
        self._state.update(cycle=cycle, attended_count=attended_count, status="running")

    def snapshot(self) -> dict:
        return dict(self._state)

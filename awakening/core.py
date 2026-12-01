"""Coordinator for the first inspectable cognitive loop."""
from dataclasses import dataclass
from typing import Any
from .workspace import GlobalWorkspace, WorkspaceEvent
from .memory import EpisodicMemory
from .self_model import SelfModel
from .metacognition import Metacognition
from .world_model import WorldModel

@dataclass
class CognitiveSnapshot:
    cycle: int
    workspace: list[dict[str, Any]]
    memory_size: int
    self_state: dict[str, Any]
    metacognition: dict[str, Any]
    prediction_errors: list[dict[str, Any]]

class AwakeningCore:
    """A deterministic, CPU-light baseline; not a model of phenomenal experience."""
    def __init__(self, workspace_capacity: int = 16, memory_path: str | None = None) -> None:
        self.workspace = GlobalWorkspace(capacity=workspace_capacity)
        self.memory = EpisodicMemory(db_path=memory_path)
        self.self_model = SelfModel()
        self.metacognition = Metacognition()
        self.world_model = WorldModel()
        self.cycle = 0

    def observe(self, kind: str, payload: dict[str, Any], salience: float = 0.5) -> None:
        event = WorkspaceEvent(kind=kind, payload=payload, salience=salience, cycle=self.cycle)
        self.workspace.publish(event)

    def step(self) -> CognitiveSnapshot:
        self.cycle += 1
        attended = self.workspace.attend()
        for event in attended:
            self.memory.remember(event.to_dict())
            prediction = self.world_model.predict(event.kind)
            error = 0.0 if prediction == event.kind else 1.0
            self.metacognition.record(prediction_error=error)
            self.world_model.record_error(event.kind, prediction, error)
            self.world_model.learn(event.kind)
        self.self_model.update(cycle=self.cycle, attended_count=len(attended))
        return CognitiveSnapshot(
            cycle=self.cycle,
            workspace=[e.to_dict() for e in attended],
            memory_size=len(self.memory),
            self_state=self.self_model.snapshot(),
            metacognition=self.metacognition.snapshot(),
            prediction_errors=self.world_model.errors(),
        )

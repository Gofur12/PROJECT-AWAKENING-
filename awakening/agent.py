"""Permission-gated local task planner; never executes arbitrary shell commands."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Callable

@dataclass
class ProposedAction:
    description: str
    operation: str
    approved: bool = False

class SafeAgent:
    ALLOWED = {"remember_note", "summarize_memory", "run_cognitive_cycle"}
    def __init__(self, core, audit: Callable[[dict], None] | None = None) -> None:
        self.core = core
        self.audit = audit or (lambda item: None)
        self.pending: list[ProposedAction] = []

    def propose(self, description: str, operation: str) -> ProposedAction:
        if operation not in self.ALLOWED:
            raise ValueError("Operation is not in the safe local allowlist.")
        action = ProposedAction(description, operation)
        self.pending.append(action)
        self.audit({"event": "action_proposed", "description": description, "operation": operation})
        return action

    def approve(self, index: int, payload: str = "") -> str:
        action = self.pending[index]
        if action.approved:
            raise ValueError("Action has already been approved.")
        action.approved = True
        if action.operation == "remember_note":
            self.core.memory.remember({"kind": "agent_note", "payload": {"text": payload or action.description}})
            result = "Catatan disimpan secara lokal."
        elif action.operation == "summarize_memory":
            result = f"Tersimpan {len(self.core.memory)} episode. Contoh terbaru: {self.core.memory.recent(3)}"
        else:
            result = f"Siklus selesai: {self.core.step().cycle}"
        self.audit({"event": "action_executed", "operation": action.operation, "result": result})
        return result

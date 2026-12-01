import json

from awakening.agent import SafeAgent
from awakening.learning import OnlineLearner
from awakening.vision import image_info


class MemoryStub:
    def __init__(self):
        self.items = []
    def remember(self, item):
        self.items.append(item)
    def recent(self, limit=10):
        return self.items[-limit:]
    def __len__(self):
        return len(self.items)


class CoreStub:
    def __init__(self):
        self.memory = MemoryStub()
        self.cycles = 0
    def step(self):
        self.cycles += 1
        return type("Snapshot", (), {"cycle": self.cycles})()


def test_online_learner_persists(tmp_path):
    path = tmp_path / "learner.json"
    learner = OnlineLearner(str(path))
    learner.learn({"signal": 1.0}, "yes")
    restored = OnlineLearner(str(path))
    assert restored.examples == 1
    assert "yes" in restored.predict({"signal": 1.0})


def test_safe_agent_requires_approval_and_allowlist():
    core = CoreStub()
    agent = SafeAgent(core)
    action = agent.propose("Save this", "remember_note")
    assert not action.approved
    assert len(core.memory) == 0
    result = agent.approve(0)
    assert action.approved
    assert len(core.memory) == 1
    assert "disimpan" in result
    try:
        agent.propose("Run shell", "shell")
    except ValueError:
        pass
    else:
        raise AssertionError("Unsafe operation should be rejected")


def test_png_metadata(tmp_path):
    # Minimal PNG header with a 2x3 IHDR dimension field.
    import struct
    data = b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR" + struct.pack(">II", 2, 3) + b"\x08\x02\x00\x00\x00"
    path = tmp_path / "tiny.png"
    path.write_bytes(data)
    info = image_info(str(path))
    assert info["width"] == 2
    assert info["height"] == 3

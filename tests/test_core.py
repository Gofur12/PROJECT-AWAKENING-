from awakening.core import AwakeningCore
from awakening.memory import EpisodicMemory
from awakening.workspace import GlobalWorkspace, WorkspaceEvent

def test_workspace_prefers_salient_events():
    ws = GlobalWorkspace(capacity=8)
    ws.publish(WorkspaceEvent("low", {}, 0.1))
    ws.publish(WorkspaceEvent("high", {}, 0.9))
    assert [e.kind for e in ws.attend(1)] == ["high"]

def test_core_records_observation_and_advances_cycle(tmp_path):
    core = AwakeningCore(memory_path=str(tmp_path / "core.sqlite3"))
    core.observe("sensor", {"value": 1}, salience=0.8)
    snapshot = core.step()
    assert snapshot.cycle == 1 and snapshot.memory_size == 1
    assert snapshot.workspace[0]["kind"] == "sensor"
    core.memory.close()

def test_workspace_capacity_is_validated():
    try: GlobalWorkspace(capacity=0)
    except ValueError: return
    assert False, "expected ValueError"

def test_episodic_memory_survives_reopen(tmp_path):
    db = tmp_path / "episodes.sqlite3"
    with EpisodicMemory(db_path=db) as memory:
        memory.remember({"kind": "observation", "payload": {"temperature": 22}})
        assert len(memory) == 1
    with EpisodicMemory(db_path=db) as reopened:
        assert reopened.recent()[0]["payload"]["temperature"] == 22

def test_memory_filter_and_capacity(tmp_path):
    with EpisodicMemory(db_path=tmp_path / "bounded.sqlite3", capacity=2) as memory:
        memory.remember({"kind": "a", "value": 1})
        memory.remember({"kind": "b", "value": 2})
        memory.remember({"kind": "a", "value": 3})
        assert len(memory) == 2
        assert [item["value"] for item in memory.recent(kind="a")] == [3]
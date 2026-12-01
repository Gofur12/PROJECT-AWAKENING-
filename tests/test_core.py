from awakening.core import AwakeningCore
from awakening.workspace import GlobalWorkspace, WorkspaceEvent

def test_workspace_prefers_salient_events():
    ws = GlobalWorkspace(capacity=8)
    ws.publish(WorkspaceEvent("low", {}, 0.1))
    ws.publish(WorkspaceEvent("high", {}, 0.9))
    assert [e.kind for e in ws.attend(1)] == ["high"]

def test_core_records_observation_and_advances_cycle():
    core = AwakeningCore()
    core.observe("sensor", {"value": 1}, salience=0.8)
    snapshot = core.step()
    assert snapshot.cycle == 1
    assert snapshot.memory_size == 1
    assert snapshot.workspace[0]["kind"] == "sensor"

def test_workspace_capacity_is_validated():
    try:
        GlobalWorkspace(capacity=0)
    except ValueError:
        return
    assert False, "expected ValueError"

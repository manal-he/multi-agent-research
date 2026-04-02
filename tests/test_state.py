"""Tests unitaires pour le state."""

from app.state import ResearchState


def test_research_state_creation():
    """Test que le ResearchState peut etre cree avec les valeurs par defaut."""
    state: ResearchState = {
        "query": "Test query",
        "research_plan": [],
        "sources": [],
        "analysis": {},
        "report": "",
        "messages": [],
        "iteration_count": 0,
        "status": "researching",
        "error": None,
    }
    assert state["query"] == "Test query"
    assert state["status"] == "researching"
    assert state["iteration_count"] == 0
    assert state["sources"] == []


def test_messages_accumulate():
    """Test que les messages s'accumulent via operator.add."""
    messages1 = [{"agent": "orchestrator", "content": "Step 1"}]
    messages2 = [{"agent": "researcher", "content": "Step 2"}]
    combined = messages1 + messages2  # operator.add
    assert len(combined) == 2
    assert combined[0]["agent"] == "orchestrator"
    assert combined[1]["agent"] == "researcher"

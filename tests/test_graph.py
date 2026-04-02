"""Tests unitaires pour le routing du graphe."""

from app.graph import route_orchestrator


def test_route_research():
    """Test que le routeur envoie vers research."""
    state = {"status": "researching", "iteration_count": 1}
    assert route_orchestrator(state) == "research"


def test_route_analyze():
    """Test que le routeur envoie vers analyze."""
    state = {"status": "analyzing", "iteration_count": 2}
    assert route_orchestrator(state) == "analyze"


def test_route_write():
    """Test que le routeur envoie vers write."""
    state = {"status": "writing", "iteration_count": 3}
    assert route_orchestrator(state) == "write"


def test_route_done():
    """Test que le routeur envoie vers end."""
    state = {"status": "done", "iteration_count": 4}
    assert route_orchestrator(state) == "end"


def test_route_max_iterations():
    """Test la securite anti-boucle infinie."""
    state = {"status": "researching", "iteration_count": 11}
    assert route_orchestrator(state) == "end"

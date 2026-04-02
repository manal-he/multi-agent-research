"""Configuration pytest."""

import pytest


@pytest.fixture
def sample_state():
    """Fixture : etat initial pour les tests."""
    return {
        "query": "Quelles sont les avancees en IA en 2024 ?",
        "research_plan": [],
        "sources": [],
        "analysis": {},
        "report": "",
        "messages": [],
        "iteration_count": 0,
        "status": "researching",
        "error": None,
    }


@pytest.fixture
def sample_sources():
    """Fixture : sources de test."""
    return [
        {
            "title": "Article sur l'IA",
            "url": "https://example.com/ai",
            "content": "Les avancees en IA incluent les LLMs...",
            "query": "IA 2024",
        },
        {
            "title": "Progres en deep learning",
            "url": "https://example.com/dl",
            "content": "Le deep learning continue d'evoluer...",
            "query": "IA 2024",
        },
        {
            "title": "Agents autonomes",
            "url": "https://example.com/agents",
            "content": "Les agents IA multi-agents gagnent en popularite...",
            "query": "agents IA",
        },
    ]

"""LangGraph Workflow — Construction du graphe multi-agent.

Graphe oriente avec etat partage :
  orchestrate -> (research | analyze | write | END)
  research -> orchestrate
  analyze -> orchestrate
  write -> END
"""

from langgraph.graph import StateGraph, END
from app.state import ResearchState
from app.agents import orchestrator, researcher, analyst, writer


def route_orchestrator(state: ResearchState) -> str:
    """Routing conditionnel : l'orchestrateur decide de la prochaine etape.

    Retourne le nom du noeud suivant en fonction du status.
    Securite : force END si trop d'iterations.
    """
    if state.get("iteration_count", 0) > 10:
        return "end"

    status = state.get("status", "researching")

    if status == "researching":
        return "research"
    elif status == "analyzing":
        return "analyze"
    elif status == "writing":
        return "write"
    elif status == "done":
        return "end"
    else:
        return "end"


def build_graph() -> StateGraph:
    """Construit et compile le graphe LangGraph."""
    graph = StateGraph(ResearchState)

    # Ajouter les noeuds (agents)
    graph.add_node("orchestrate", orchestrator.run)
    graph.add_node("research", researcher.run)
    graph.add_node("analyze", analyst.run)
    graph.add_node("write", writer.run)

    # Point d'entree
    graph.set_entry_point("orchestrate")

    # Edges conditionnels — l'orchestrateur decide
    graph.add_conditional_edges(
        "orchestrate",
        route_orchestrator,
        {
            "research": "research",
            "analyze": "analyze",
            "write": "write",
            "end": END,
        },
    )

    # Edges fixes — apres chaque agent, retour a l'orchestrateur
    graph.add_edge("research", "orchestrate")
    graph.add_edge("analyze", "orchestrate")
    graph.add_edge("write", END)

    return graph.compile()


# Instance globale du graphe compile
research_graph = build_graph()

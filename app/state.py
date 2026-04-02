"""ResearchState — L'etat partage entre tous les agents via LangGraph."""

from typing import TypedDict, List, Optional, Annotated
import operator


class ResearchState(TypedDict):
    """Etat partage entre tous les noeuds du graphe LangGraph.

    Chaque agent lit et ecrit dans ce state.
    Le champ `messages` utilise operator.add pour accumuler (append).
    """

    query: str                                    # Question de l'utilisateur
    research_plan: List[str]                      # Plan genere par l'orchestrateur
    sources: List[dict]                           # Sources trouvees par le Researcher
    analysis: dict                                # Analyse structuree de l'Analyst
    report: str                                   # Rapport final du Writer
    messages: Annotated[List, operator.add]        # Historique (append-only)
    iteration_count: int                          # Compteur anti-boucle infinie
    status: str                                   # 'researching'|'analyzing'|'writing'|'done'
    error: Optional[str]                          # Erreur eventuelle

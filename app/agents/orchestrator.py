"""Orchestrator Agent — Le Chef d'Orchestre.

Planifie, route et gere le state. Decide quelle etape suivante
en fonction de l'etat actuel de la recherche.
"""

import json
from langchain_google_genai import ChatGoogleGenerativeAI
from app.state import ResearchState
from app.config import settings

ORCHESTRATOR_PROMPT = """Tu es l'orchestrateur d'un systeme de recherche multi-agents.
Analyse l'etat actuel et decide la prochaine etape.

Regles de decision :
- Si pas de plan de recherche : genere un plan (liste de sous-questions) et retourne 'researching'
- Si sources < 3 : retourne 'researching'
- Si analysis est vide et sources >= 3 : retourne 'analyzing'
- Si report est vide et analysis est complet : retourne 'writing'
- Si rapport genere : retourne 'done'

Retourne UNIQUEMENT du JSON valide : {"status": "...", "research_plan": [...]}
Le research_plan est optionnel, seulement si tu generes un nouveau plan.
"""


def _summarize_state(state: ResearchState) -> str:
    """Resume l'etat pour le prompt (evite d'envoyer tout le contenu)."""
    return json.dumps(
        {
            "query": state.get("query", ""),
            "num_sources": len(state.get("sources", [])),
            "has_analysis": bool(state.get("analysis")),
            "has_report": bool(state.get("report")),
            "iteration": state.get("iteration_count", 0),
            "plan": state.get("research_plan", []),
        },
        ensure_ascii=False,
    )


async def run(state: ResearchState) -> dict:
    """Execute l'orchestrateur : decide la prochaine etape."""
    count = state.get("iteration_count", 0) + 1

    # Securite anti-boucle infinie
    if count > settings.max_iterations:
        return {
            "status": "done",
            "iteration_count": count,
            "messages": [
                {"agent": "orchestrator", "content": "Limite d'iterations atteinte, arret force."}
            ],
        }

    llm = ChatGoogleGenerativeAI(
        model=settings.gemini_model,
        google_api_key=settings.gemini_api_key,
        temperature=0,
    )

    prompt = ORCHESTRATOR_PROMPT + f"\n\nETAT ACTUEL:\n{_summarize_state(state)}"
    response = await llm.ainvoke(prompt)

    # Parser la reponse JSON du LLM
    try:
        content = response.content.strip()
        # Nettoyer les blocs markdown ```json ... ```
        if content.startswith("```"):
            content = content.split("\n", 1)[1].rsplit("```", 1)[0].strip()
        parsed = json.loads(content)
    except (json.JSONDecodeError, IndexError):
        # Fallback : deduire le status depuis l'etat
        sources = state.get("sources", [])
        analysis = state.get("analysis", {})
        report = state.get("report", "")
        if report:
            parsed = {"status": "done"}
        elif analysis:
            parsed = {"status": "writing"}
        elif len(sources) >= 3:
            parsed = {"status": "analyzing"}
        else:
            parsed = {"status": "researching"}

    result = {
        "status": parsed.get("status", "researching"),
        "iteration_count": count,
        "messages": [
            {
                "agent": "orchestrator",
                "content": f"Iteration {count}: status -> {parsed.get('status', 'researching')}",
            }
        ],
    }

    # Si le LLM a genere un plan de recherche
    if "research_plan" in parsed and parsed["research_plan"]:
        result["research_plan"] = parsed["research_plan"]

    return result

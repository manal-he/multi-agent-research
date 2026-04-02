"""Analyst Agent — L'Analyste.

Compare les sources, detecte les contradictions,
score la fiabilite et genere une analyse structuree.
"""

import json
from langchain_google_genai import ChatGoogleGenerativeAI
from app.state import ResearchState
from app.config import settings

ANALYST_PROMPT = """Tu es un analyste expert. Analyse les sources suivantes pour repondre a la question.

QUESTION : {query}

SOURCES :
{sources_text}

Genere une analyse structuree en JSON :
{{
  "themes": ["theme1", "theme2", ...],
  "key_findings": ["finding1", "finding2", ...],
  "contradictions": ["contradiction1 (source X vs source Y)", ...],
  "confidence_scores": {{"source_title": 0.0-1.0, ...}},
  "synthesis": "Synthese globale en 2-3 paragraphes"
}}

Retourne UNIQUEMENT du JSON valide.
"""


def _format_sources(sources: list[dict]) -> str:
    """Formate les sources pour le prompt."""
    parts = []
    for i, s in enumerate(sources, 1):
        parts.append(
            f"[Source {i}] {s.get('title', 'Sans titre')}\n"
            f"URL: {s.get('url', '')}\n"
            f"Contenu: {s.get('content', '')[:500]}\n"
        )
    return "\n---\n".join(parts)


async def run(state: ResearchState) -> dict:
    """Execute l'analyste : compare et analyse les sources."""
    sources = state.get("sources", [])
    query = state["query"]

    if not sources:
        return {
            "analysis": {"error": "Aucune source a analyser"},
            "messages": [
                {"agent": "analyst", "content": "Aucune source disponible pour l'analyse."}
            ],
        }

    llm = ChatGoogleGenerativeAI(
        model=settings.gemini_model,
        google_api_key=settings.gemini_api_key,
        temperature=0.1,
    )

    prompt = ANALYST_PROMPT.format(
        query=query,
        sources_text=_format_sources(sources),
    )

    response = await llm.ainvoke(prompt)

    # Parser la reponse JSON
    try:
        content = response.content.strip()
        if content.startswith("```"):
            content = content.split("\n", 1)[1].rsplit("```", 1)[0].strip()
        analysis = json.loads(content)
    except (json.JSONDecodeError, IndexError):
        analysis = {
            "themes": [],
            "key_findings": [response.content[:500]],
            "contradictions": [],
            "confidence_scores": {},
            "synthesis": response.content,
        }

    return {
        "analysis": analysis,
        "messages": [
            {
                "agent": "analyst",
                "content": f"Analyse terminee: {len(analysis.get('themes', []))} themes, "
                f"{len(analysis.get('contradictions', []))} contradictions detectees.",
            }
        ],
    }

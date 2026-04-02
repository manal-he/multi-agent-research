"""Writer Agent — Le Redacteur.

Genere le rapport final en Markdown structure avec citations.
"""

from langchain_google_genai import ChatGoogleGenerativeAI
from app.state import ResearchState
from app.config import settings
from app.tools.document import format_sources_section, save_report

WRITER_PROMPT = """Tu es un redacteur technique expert. Genere un rapport de recherche complet en Markdown.

QUESTION : {query}

ANALYSE :
- Themes : {themes}
- Decouvertes cles : {findings}
- Contradictions : {contradictions}
- Synthese : {synthesis}

SOURCES DISPONIBLES :
{sources_text}

INSTRUCTIONS :
1. Titre avec # suivi de la question
2. Section ## Resume executif (3-5 phrases)
3. Sections ## pour chaque theme principal
4. Cite les sources avec [Source N] dans le texte
5. Section ## Contradictions et limites (si applicable)
6. Section ## Conclusion
7. La section Sources sera ajoutee automatiquement

Ecris en francais. Sois factuel et precis.
"""


def _format_sources_for_prompt(sources: list[dict]) -> str:
    """Formate les sources pour le prompt du writer."""
    parts = []
    for i, s in enumerate(sources, 1):
        parts.append(
            f"[Source {i}] {s.get('title', 'Sans titre')} — {s.get('url', '')}\n"
            f"Extrait: {s.get('content', '')[:300]}"
        )
    return "\n\n".join(parts)


async def run(state: ResearchState) -> dict:
    """Execute le writer : genere le rapport final Markdown."""
    query = state["query"]
    sources = state.get("sources", [])
    analysis = state.get("analysis", {})

    llm = ChatGoogleGenerativeAI(
        model=settings.gemini_model,
        google_api_key=settings.gemini_api_key,
        temperature=0.3,
    )

    prompt = WRITER_PROMPT.format(
        query=query,
        themes=", ".join(analysis.get("themes", ["Non defini"])),
        findings="\n".join(f"- {f}" for f in analysis.get("key_findings", [])),
        contradictions="\n".join(f"- {c}" for c in analysis.get("contradictions", ["Aucune"])),
        synthesis=analysis.get("synthesis", "Non disponible"),
        sources_text=_format_sources_for_prompt(sources),
    )

    response = await llm.ainvoke(prompt)
    report_body = response.content

    # Ajouter la section sources
    report = report_body + "\n" + format_sources_section(sources)

    # Sauvegarder le rapport
    filepath = save_report(report, query)

    return {
        "report": report,
        "status": "done",
        "messages": [
            {
                "agent": "writer",
                "content": f"Rapport genere et sauvegarde: {filepath}",
            }
        ],
    }

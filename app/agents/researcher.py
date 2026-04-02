"""Researcher Agent — Le Chercheur.

Recherche web et extraction de contenu.
Utilise Tavily pour la recherche et BeautifulSoup pour le scraping.
"""

import asyncio
from app.state import ResearchState
from app.tools.web_search import web_search
from app.tools.scraper import scrape_urls_parallel
from app.config import settings


async def run(state: ResearchState) -> dict:
    """Execute le researcher : recherche web + scraping parallele."""
    query = state["query"]
    plan = state.get("research_plan", [query])
    existing_sources = state.get("sources", [])

    all_new_sources = []

    # Limiter a 3 sous-requetes max
    for sub_query in plan[:3]:
        # Recherche web via Tavily
        try:
            results = web_search.invoke({"query": sub_query, "max_results": 5})
        except Exception as e:
            results = []

        if not results:
            continue

        # Scraping parallele des URLs trouvees
        urls = [r["url"] for r in results[:5]]
        contents = await scrape_urls_parallel(urls)

        for result, content in zip(results, contents):
            if content is not None:
                all_new_sources.append(
                    {
                        "title": result["title"],
                        "url": result["url"],
                        "content": content[:1000],
                        "query": sub_query,
                    }
                )

        # Respecter la limite de sources
        if len(existing_sources) + len(all_new_sources) >= settings.max_sources:
            break

    # Deduplication par URL
    seen_urls = {s["url"] for s in existing_sources}
    unique_sources = [s for s in all_new_sources if s["url"] not in seen_urls]

    return {
        "sources": existing_sources + unique_sources,
        "messages": [
            {
                "agent": "researcher",
                "content": f"Trouve {len(unique_sources)} nouvelles sources (total: {len(existing_sources) + len(unique_sources)})",
            }
        ],
    }

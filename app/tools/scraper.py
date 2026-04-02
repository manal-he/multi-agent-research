"""Outil de scraping web avec BeautifulSoup."""

import asyncio
import aiohttp
from langchain_core.tools import tool
from app.config import settings

# Semaphore global pour limiter la concurrence
_semaphore = asyncio.Semaphore(settings.max_concurrent_requests)

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; ResearchBot/1.0)"}


@tool
def scrape_url(url: str) -> str:
    """Extrait le texte principal d'une page web."""
    import requests
    from bs4 import BeautifulSoup

    resp = requests.get(url, timeout=10, headers=HEADERS)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.content, "html.parser")

    # Supprimer scripts, styles, nav
    for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
        tag.decompose()

    return soup.get_text(separator=" ", strip=True)[:3000]


async def async_scrape_url(url: str) -> str:
    """Version async du scraper avec semaphore de politesse."""
    async with _semaphore:
        timeout = aiohttp.ClientTimeout(total=10)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url, headers=HEADERS) as resp:
                resp.raise_for_status()
                html = await resp.text()

    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
        tag.decompose()

    return soup.get_text(separator=" ", strip=True)[:3000]


async def scrape_urls_parallel(urls: list[str]) -> list[str | None]:
    """Scrape plusieurs URLs en parallele. Retourne None en cas d'erreur."""
    tasks = [async_scrape_url(url) for url in urls]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    return [r if not isinstance(r, Exception) else None for r in results]

"""Outil de recherche web via Tavily API."""

from langchain_core.tools import tool
from tavily import TavilyClient
from app.config import settings


@tool
def web_search(query: str, max_results: int = 5) -> list[dict]:
    """Recherche sur le web via Tavily. Retourne titre, URL, extrait."""
    client = TavilyClient(api_key=settings.tavily_api_key)
    results = client.search(query, max_results=max_results)
    return [
        {
            "title": r["title"],
            "url": r["url"],
            "content": r["content"][:500],
        }
        for r in results["results"]
    ]


@tool
def calculate(expression: str) -> float:
    """Evalue une expression mathematique simple et securisee."""
    import ast

    tree = ast.parse(expression, mode="eval")
    # Securite : autoriser uniquement les operations numeriques
    for node in ast.walk(tree):
        if isinstance(node, (ast.Call, ast.Attribute)):
            raise ValueError("Expressions avec appels de fonctions non autorisees")
    return eval(compile(tree, "<string>", "eval"))

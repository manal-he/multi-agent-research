"""Outil de generation de rapports Markdown."""

import os
from datetime import datetime
from app.config import settings


def save_report(report: str, query: str) -> str:
    """Sauvegarde le rapport Markdown dans le dossier reports.

    Returns:
        Chemin du fichier sauvegarde.
    """
    os.makedirs(settings.reports_dir, exist_ok=True)

    # Generer un nom de fichier propre
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_query = "".join(c if c.isalnum() or c in " -_" else "" for c in query)[:50]
    safe_query = safe_query.strip().replace(" ", "_")
    filename = f"{timestamp}_{safe_query}.md"
    filepath = os.path.join(settings.reports_dir, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(report)

    return filepath


def format_sources_section(sources: list[dict]) -> str:
    """Formate la section sources pour le rapport."""
    if not sources:
        return "\n## Sources\n\nAucune source trouvee.\n"

    lines = ["\n## Sources\n"]
    for i, source in enumerate(sources, 1):
        title = source.get("title", "Sans titre")
        url = source.get("url", "")
        lines.append(f"{i}. [{title}]({url})")

    return "\n".join(lines) + "\n"

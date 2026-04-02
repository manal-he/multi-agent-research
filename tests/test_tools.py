"""Tests unitaires pour les outils."""

import pytest
from unittest.mock import patch, MagicMock
from app.tools.document import save_report, format_sources_section


def test_format_sources_section_empty():
    """Test avec une liste vide de sources."""
    result = format_sources_section([])
    assert "Aucune source" in result


def test_format_sources_section_with_sources():
    """Test avec des sources."""
    sources = [
        {"title": "Article 1", "url": "https://example.com/1"},
        {"title": "Article 2", "url": "https://example.com/2"},
    ]
    result = format_sources_section(sources)
    assert "Article 1" in result
    assert "Article 2" in result
    assert "https://example.com/1" in result


def test_save_report(tmp_path):
    """Test la sauvegarde d'un rapport."""
    with patch("app.tools.document.settings") as mock_settings:
        mock_settings.reports_dir = str(tmp_path)
        filepath = save_report("# Test Report\nContent here", "test query")
        assert filepath.endswith(".md")
        with open(filepath, "r") as f:
            content = f.read()
        assert "# Test Report" in content


# src/collectors/__init__.py
"""
Modules de collecte d'URLs pour UK Market Analyzer

Contient les collecteurs pour différentes sources:
- Google Search: Collecte via Google Custom Search API
- Listes prêtes: Grandes entreprises UK codées en dur
"""

from .search_collector import SearchCollector

__all__ = [
    'SearchCollector'
]
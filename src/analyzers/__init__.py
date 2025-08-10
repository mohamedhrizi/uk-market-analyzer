# src/analyzers/__init__.py
"""
Modules d'analyse pour UK Market Analyzer

Contient les analyseurs pour différentes données:
- Email Finder: Extraction d'emails par scraping réel
"""

from .email_finder_real import EmailFinderReal

__all__ = [
    'EmailFinderReal'
]
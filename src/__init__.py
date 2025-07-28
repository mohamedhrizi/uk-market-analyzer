# ===== src/__init__.py =====
"""
UK Market Analyzer - Analyseur de marché britannique

Module principal pour la collecte et l'analyse de sites commerciaux UK
"""

__version__ = "1.0.0"
__author__ = "UK Market Analyzer Team"

# ===== src/utils/__init__.py =====
"""
Modules utilitaires pour UK Market Analyzer

Contient les outils de base:
- Logger: Système de logging centralisé
- HTTP Client: Client HTTP robuste avec retry
"""

from .logger import collector_logger, analyzer_logger, error_logger
from .http_client import http_client

__all__ = [
    'collector_logger',
    'analyzer_logger', 
    'error_logger',
    'http_client'
]

# ===== src/collectors/__init__.py =====
"""
Modules de collecte d'URLs

Contient les collecteurs pour différentes sources:
- Google Search: Collecte via Google Custom Search API
"""

from .search_collector import GoogleSearchCollector

__all__ = [
    'GoogleSearchCollector'
]

# ===== src/storage/__init__.py =====
"""
Modules de stockage et gestion des données

Contient les gestionnaires pour:
- CSV: Sauvegarde et chargement des données
- Excel: Export vers fichiers Excel
"""

from .csv_manager import CSVManager

__all__ = [
    'CSVManager'
]

# ===== config/__init__.py =====
"""
Configuration du projet UK Market Analyzer

Contient:
- Settings: Configuration générale
- API Keys: Gestion des clés API
"""

from .settings import *
from .api_keys import APIKeys

__all__ = [
    'APIKeys',
    'SCRAPING_CONFIG',
    'USER_AGENTS',
    'UK_COMMERCIAL_TLD_PATTERNS',
    'EXCLUDED_DOMAINS',
    'EXCLUDED_KEYWORDS'
]
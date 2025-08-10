# config/__init__.py
"""
Configuration du projet UK Market Analyzer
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

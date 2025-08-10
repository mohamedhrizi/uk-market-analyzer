# src/__init__.py
"""
UK Market Analyzer - Module principal

Analyseur de marché britannique pour la collecte et l'analyse de sites commerciaux UK
"""

__version__ = "2.0.0"
__author__ = "UK Market Analyzer Team"

# Import des modules principaux
from .utils.logger import collector_logger, analyzer_logger, error_logger
from .utils.http_client import http_client

__all__ = [
    'collector_logger',
    'analyzer_logger', 
    'error_logger',
    'http_client'
]